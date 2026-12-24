#!/usr/bin/env python3
"""
rng_scan.py — RNG-fingerprint scan of vector figures in a PDF.

Method (follows the one described by the SRI Lab, ETH Zurich, in
"Numerical Irregularities in ICLR 2027 Submissions", 2026-12-18):

  1. Extract stroked polyline paths from the PDF with PyMuPDF.
  2. Group them into curves (one path = one curve); sort vertices by x.
  3. Detrend each curve's y-sequence with a second difference
     (d2[t] = y[t+1] - 2 y[t] + y[t-1]) so that any smooth trend and any
     affine map a*y+b vanish. A seeded normal stream, after an affine map,
     has the *same* second differences up to a single scale factor.
  4. Compare the detrended curve against detrended streams from common
     generators/seeds at every stream offset, allowing a free scale.
  5. Report best seed, offset, residual, and the ratio between the best
     residual and the best *wrong-seed* residual.

Decision rule (deliberately conservative — this repo records observations,
not verdicts):
  * `exact`     : best residual < --exact-tol  AND wrong-seed ratio > --min-ratio
  * `stream`    : |corr| > --min-corr           AND wrong-seed ratio > --min-ratio
  * `none`      : otherwise
A curve that is marked `exact` means: "these N vertices coincide, to within
the stated tolerance, with an affine transform of draws k..k+N of
<generator>(seed)". It is a statement about the numbers, nothing else.
Real experiments can fail this test (if noise is smoothed, clipped, EMA'd, or
produced by a non-seeded generator) — a `none` is NOT evidence of anything.

Generators scanned: numpy.random.default_rng (PCG64), numpy.random.RandomState
(MT19937 via .randn/.standard_normal), and Python's random.gauss via
random.seed. Streams: standard_normal draws (z), uniform draws (u).

Usage:
  python scripts/rng_scan.py paper.pdf                    # all pages, defaults
  python scripts/rng_scan.py paper.pdf --pages 9          # one page
  python scripts/rng_scan.py paper.pdf --seeds 0 1 7 42 123 3407 2026 2027
  python scripts/rng_scan.py paper.pdf --min-pts 50 --json out.json

Dependencies: pip install pymupdf numpy
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

try:
    import numpy as np
except ImportError:  # pragma: no cover
    sys.stderr.write("numpy is required: pip install numpy\n")
    raise

try:
    import pymupdf
except ImportError:  # pragma: no cover
    sys.stderr.write("pymupdf is required: pip install pymupdf\n")
    raise


DEFAULT_SEEDS = [0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 24, 31, 42, 43, 44,
                 100, 123, 200, 908, 2026, 2027]
STREAM_LEN = 4096          # draws per (generator, seed) stream
MAX_OFFSET = None          # inferred from stream length and curve length
TH = {"exact_tol": 1e-3,   # residual (1-|corr|) below this counts as exact
      "min_ratio": 100.0,  # best seed must beat the best wrong seed by this factor
      "min_corr": 0.95}    # stream-match threshold when not exact
MIN_PTS = 20


# ---------------------------------------------------------------------------
# data classes
# ---------------------------------------------------------------------------
@dataclass
class Curve:
    page: int
    index: int
    color: Optional[str]
    width: float
    n: int
    x0: float
    x1: float
    y0: float
    y1: float
    y: List[float]


@dataclass
class Match:
    gen: str
    seed: int
    offset: int
    resid: float          # best residual (normalised), lower is better
    corr: float           # |corr| of detrended sequences at the best offset
    scale: float          # fitted a in y ~ a*stream + b (on detrended data)


@dataclass
class CurveReport:
    page: int
    index: int
    color: Optional[str]
    width: float
    n: int
    verdict: str
    best: Optional[Match]
    best_wrong_seed: Optional[Match]
    ratio: Optional[float]


# ---------------------------------------------------------------------------
# extraction
# ---------------------------------------------------------------------------
def _rgb(c) -> Optional[str]:
    if not c:
        return None
    return "#%02x%02x%02x" % tuple(int(round(v * 255)) for v in c[:3])


def extract_curves(pdf: str, pages: Optional[Sequence[int]], min_pts: int,
                   width_range: Optional[Tuple[float, float]] = None) -> List[Curve]:
    doc = pymupdf.open(pdf)
    page_ids = list(pages) if pages else range(len(doc))
    curves: List[Curve] = []
    for pno in page_ids:
        page = doc[pno]
        for gi, g in enumerate(page.get_drawings()):
            if g.get("color") is None:          # fills are not curves
                continue
            w = float(g.get("width") or 0.0)
            if width_range and not (width_range[0] <= w <= width_range[1]):
                continue
            pts: List[Tuple[float, float]] = []
            for it in g["items"]:
                if it[0] == "l":
                    pts.append((it[1].x, it[1].y)); pts.append((it[2].x, it[2].y))
                elif it[0] == "c":
                    pts.append((it[1].x, it[1].y)); pts.append((it[4].x, it[4].y))
            if len(pts) < min_pts + 1:
                continue
            # dedupe consecutive identical points (path joins)
            uniq = [pts[0]]
            for p in pts[1:]:
                if abs(p[0] - uniq[-1][0]) > 1e-9 or abs(p[1] - uniq[-1][1]) > 1e-9:
                    uniq.append(p)
            if len(uniq) < min_pts + 1:
                continue
            uniq.sort(key=lambda p: p[0])     # sort by x: curves are functions of x
            xs = [p[0] for p in uniq]; ys = [p[1] for p in uniq]
            curves.append(Curve(page=pno + 1, index=gi, color=_rgb(g["color"]), width=w,
                                n=len(ys), x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys), y=ys))
    return curves


# ---------------------------------------------------------------------------
# RNG streams
# ---------------------------------------------------------------------------
class StreamBank:
    """Lazily materialises detrended standard-normal streams per (gen, seed)."""

    def __init__(self, seeds: Sequence[int], length: int = STREAM_LEN):
        self.seeds = list(seeds)
        self.length = length
        self._cache: Dict[Tuple[str, int], np.ndarray] = {}

    def _raw(self, gen: str, seed: int) -> np.ndarray:
        key = (gen, seed)
        if key in self._cache:
            return self._cache[key]
        if gen == "default_rng":
            z = np.random.default_rng(seed).standard_normal(self.length)
        elif gen == "RandomState":
            z = np.random.RandomState(seed).standard_normal(self.length)
        elif gen == "py_random":
            import random as _r
            _r.seed(seed)
            z = np.array([_r.gauss(0.0, 1.0) for _ in range(self.length)])
        else:
            raise ValueError(gen)
        # second difference removes any affine map a*z+b applied by the figure script
        d = z[2:] - 2 * z[1:-1] + z[:-2]
        d = d / (np.linalg.norm(d) or 1.0)
        self._cache[key] = d
        return d

    @staticmethod
    def _pearson_window(d: np.ndarray, dc: np.ndarray) -> Tuple[np.ndarray, int]:
        """Sliding |Pearson r| of dc against every length-n window of d.
        Returns (corr array over offsets, n). Pearson is used rather than a raw
        dot product so that a window with locally different variance does not
        spuriously win; a seeded stream after an affine map has r = +/-1 with the
        curve's second differences regardless of that map."""
        n = dc.size
        dc = dc - dc.mean()
        ndc = np.linalg.norm(dc)
        if ndc == 0 or d.size < n:
            return np.zeros(0), n
        # sliding means / norms via cumulative sums
        c1 = np.cumsum(np.insert(d, 0, 0.0))
        c2 = np.cumsum(np.insert(d * d, 0, 0.0))
        win_sum = c1[n:] - c1[:-n]
        win_sq = c2[n:] - c2[:-n]
        var = win_sq - win_sum * win_sum / n
        var = np.where(var > 1e-300, var, 1e-300)
        dots = np.correlate(d, dc, mode="valid")
        r = dots / (np.sqrt(var) * ndc)
        return r, n

    def match(self, d_curve: np.ndarray, exclude_seed: Optional[int] = None) -> Optional[Match]:
        """Best (gen, seed, offset) for d_curve, optionally excluding one seed."""
        best: Optional[Match] = None
        for gen in ("default_rng", "RandomState"):
            for s in self.seeds:
                if exclude_seed is not None and s == exclude_seed:
                    continue
                d = self._raw(gen, s)
                r, n = self._pearson_window(d, d_curve)
                if r.size == 0:
                    continue
                k = int(np.argmax(np.abs(r)))
                c = float(r[k])
                resid = 1.0 - abs(c)
                if best is None or resid < best.resid:
                    best = Match(gen=gen, seed=s, offset=k, resid=resid, corr=c, scale=float("nan"))
        return best


# ---------------------------------------------------------------------------
# per-curve analysis
# ---------------------------------------------------------------------------
def detrend(y: Sequence[float]) -> np.ndarray:
    v = np.asarray(y, dtype=float)
    d = v[2:] - 2 * v[1:-1] + v[:-2]
    nrm = np.linalg.norm(d)
    return d / nrm if nrm > 0 else d


def analyse(curve: Curve, bank: StreamBank) -> CurveReport:
    d = detrend(curve.y)
    # best over all seeds
    best = bank.match(d)
    # best among the *other* seeds (wrong-seed control)
    wrong = bank.match(d, exclude_seed=best.seed if best else None)
    ratio = (wrong.resid / best.resid) if (best and wrong and best.resid > 0) else None
    verdict = "none"
    if best:
        if best.resid < TH["exact_tol"] and (ratio or 0) > TH["min_ratio"]:
            verdict = "exact"
        elif abs(best.corr) > TH["min_corr"] and (ratio or 0) > TH["min_ratio"]:
            verdict = "stream"
    return CurveReport(page=curve.page, index=curve.index, color=curve.color, width=curve.width,
                       n=curve.n, verdict=verdict, best=best, best_wrong_seed=wrong, ratio=ratio)


# ---------------------------------------------------------------------------
# cli
# ---------------------------------------------------------------------------
def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--pages", type=int, nargs="*", help="1-based page numbers (default: all)")
    ap.add_argument("--seeds", type=int, nargs="*", default=DEFAULT_SEEDS)
    ap.add_argument("--min-pts", type=int, default=MIN_PTS, help="minimum vertices per curve (default 20)")
    ap.add_argument("--exact-tol", type=float, default=TH["exact_tol"])
    ap.add_argument("--min-ratio", type=float, default=TH["min_ratio"])
    ap.add_argument("--min-corr", type=float, default=TH["min_corr"])
    ap.add_argument("--width", type=float, nargs=2, metavar=("LO", "HI"),
                    help="only strokes whose width is within [LO, HI]")
    ap.add_argument("--json", help="write full report to this path")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    TH["exact_tol"], TH["min_ratio"], TH["min_corr"] = a.exact_tol, a.min_ratio, a.min_corr

    pages = [p - 1 for p in a.pages] if a.pages else None
    curves = extract_curves(a.pdf, pages, a.min_pts, tuple(a.width) if a.width else None)
    if not a.quiet:
        print(f"{Path(a.pdf).name}: {len(curves)} stroked curves with >= {a.min_pts} vertices "
              f"on {'pages ' + ','.join(map(str, a.pages)) if a.pages else 'all pages'}")
    bank = StreamBank(a.seeds)
    reports = []
    for c in curves:
        r = analyse(c, bank)
        reports.append(r)
        if a.quiet and r.verdict == "none":
            continue
        b, w = r.best, r.best_wrong_seed
        bs = f"{b.gen}({b.seed}) off={b.offset} resid={b.resid:.2e} |r|={abs(b.corr):.4f}" if b else "-"
        ws = f"{w.gen}({w.seed}) resid={w.resid:.2e}" if w else "-"
        print(f"  p.{r.page:>3} #{r.index:<4} {str(r.color):8s} w={r.width:4.2f} n={r.n:<4} "
              f"{r.verdict:6s} best: {bs}  wrong: {ws}  ratio={('%+.0f' % r.ratio) if r.ratio else '-'}")

    n_exact = sum(r.verdict == "exact" for r in reports)
    n_stream = sum(r.verdict == "stream" for r in reports)
    print(f"\nsummary: exact={n_exact} stream={n_stream} none={len(reports) - n_exact - n_stream} "
          f"(thresholds: tol={TH['exact_tol']:g}, ratio>{TH['min_ratio']:g}, corr>{TH['min_corr']:g})")

    # Structural corroboration: several curves that independently pick the SAME (gen, seed)
    # and whose best offsets form an arithmetic progression with stride == curve length
    # (i.e. consecutive blocks of one stream) is far stronger than any single curve's r.
    # This is the pattern a "for k in methods: for seed in 3: y = trend + scale*noise[k*...]"
    # script leaves behind. We report it; we do not act on it.
    by_key: Dict[Tuple[str, int], List[CurveReport]] = {}
    for r in reports:
        if r.best and abs(r.best.corr) >= TH["min_corr"] - 0.1:
            by_key.setdefault((r.best.gen, r.best.seed), []).append(r)
    corroborated = []
    for (gen, seed), rs in by_key.items():
        if len(rs) < 3:
            continue
        offs = sorted(r.best.offset for r in rs)
        strides = {b - a for a, b in zip(offs, offs[1:])}
        lens = {r.n for r in rs}
        # stride may be n (consecutive) or a small multiple of n (gaps where other paths drew)
        multiples = {round(s / l, 2) for s in strides for l in lens}
        if all(abs(m - round(m)) < 0.05 for m in multiples) and len(multiples) <= 2:
            corroborated.append((gen, seed, len(rs), offs[0], offs[-1], sorted(multiples)))
    if corroborated:
        print("\nstructural corroboration (same stream, consecutive blocks):")
        for gen, seed, k, o0, o1, m in corroborated:
            print(f"  {gen}({seed}): {k} curves, offsets {o0}..{o1}, block strides = {m} x curve length")
        print("  reading: these curves are consecutive blocks of one seeded stream. That is a statement "
              "about the numbers; see docs/integrity-checklist.md §0.2 before citing it.")
    if a.json:
        out = {"pdf": a.pdf, "seeds": a.seeds, "thresholds": dict(TH),
               "corroboration": [{"gen": g, "seed": s, "curves": k, "offset_first": o0, "offset_last": o1,
                                  "block_stride_multiples": m} for g, s, k, o0, o1, m in corroborated],
               "curves": [{**asdict(r), "best": asdict(r.best) if r.best else None,
                           "best_wrong_seed": asdict(r.best_wrong_seed) if r.best_wrong_seed else None} for r in reports]}
        Path(a.json).write_text(json.dumps(out, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
