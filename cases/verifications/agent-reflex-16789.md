# Verification record — Agent-Reflex (ICLR 2027 #16789), Figure 4(b)

> **What this file is.** A first-party reproduction log. It records what *we* ran, on *which* file, and what came out. It restates the SRI Lab observation in our own pipeline; where our result is weaker than theirs we say so. It is **not** a finding about intent (see [`DISCLAIMER.md`](../../DISCLAIMER.md)). Template for further records: [`docs/integrity-checklist.md`](../../docs/integrity-checklist.md) §0.2 / Appendix C.
>
> **Status of the paper (as of 2026-12-24).** Accepted at ICLR 2027 on 2026-12-17. After the SRI audit (2026-12-18) the first author posted a [public apology](https://github.com/RUC-NLPIR/Agent-Reflex/issues/9) (Fig. 4(b) an "AI-generated placeholder left by mistake"), uploaded a correction bundle, and retracted the comparative claims of Fig. 4(b). The arXiv preprint **2610.17953 was withdrawn on 2026-12-21 12:09:57 UTC** (v2, 1 KB) by Guanting Dong; the withdrawal comment reads: *"We request withdrawal of the manuscript because certain calculation errors require further verification."* Committee decision pending.

## 1. Inputs

| Item | Value |
|---|---|
| File scanned | arXiv **2610.17953v1** (the 2026-10-13 submission version, 27 pages) — <https://arxiv.org/pdf/2610.17953v1> |
| SHA-256 | `4fff88210c593ddea9af668aed934e5dc1792f92d8441477e774192a7f6de16c` |
| Size | 2,243,808 bytes |
| Page scanned | p. 9 (Figure 4; panel (b) is the right-hand axes, x ∈ [329.1, 532.0] pt) |
| Tool | [`scripts/rng_scan.py`](../../scripts/rng_scan.py) @ this commit · PyMuPDF 1.28.2 · NumPy 2.5.5 · Python 3.13 |
| Command | `python scripts/rng_scan.py agent-reflex-v1.pdf --pages 9 --min-pts 50 --json scan_p9.json` |
| Wall time | ≈3 s |

The current (v2) arXiv record is a 1 KB withdrawal stub; only v1 contains the figure. OpenReview's PDF endpoint returned HTTP 403 to an unauthenticated client at check time, so the arXiv v1 copy was used. The ICLR camera-ready PDF is reported by SRI as unchanged for this figure; we did not independently verify that.

## 2. What the PDF contains (extraction stage)

`page.get_drawings()` on p. 9 returns **152 path objects**. Filtering to stroked polylines with ≥ 50 vertices yields exactly **24 curves**:

| Stroke width | Count | Role (per figure caption) | Vertices each | x spacing |
|---|---|---|---|---|
| 0.46 pt | 18 | "3 seed runs (faint)" — 6 methods × 3 | 101 | constant 2.028 pt |
| 1.32 pt | 6 | "bold mean" — one per method | 101 | constant 2.028 pt |

Colours (6 methods): `#c3c9d2 #7f96ad #3c8b68 #bd5e2d #2f6fa8 #9d1f38`. Total plotted vertices: **24 × 101 = 2,424** — the same count SRI reports.

## 3. Fingerprint stage (method)

For each curve `y[0..100]`:
1. Second difference `d²y[t] = y[t+1] − 2y[t] + y[t−1]` (n = 99). This removes any smooth trend and is invariant to an affine map `a·y + b`.
2. Sliding **Pearson correlation** of `d²y` against `d²z` of every length-101 window of `z = default_rng(seed).standard_normal(…)` and `z = RandomState(seed).standard_normal(…)`, for seeds ∈ {0–5, 7–13, 24, 31, 42–44, 100, 123, 200, 908, 2026, 2027}.
3. Record best (gen, seed, offset, |r|), and the best |r| over all *other* seeds (wrong-seed control).

We also tested and **rejected** three alternative noise models on the first ORPO seed curve (draw order #117): moving-average smoothing (w = 2–13, lowers |r|), `cumsum(z)` (0.81), EMA(z) (≤ 0.91 at α = 0.8). Raw `standard_normal` draws give the highest correlation. We did **not** recover the exact generating script; see §5.

## 4. Results

### 4.1 The 18 faint "seed run" curves

| Statistic | Value |
|---|---|
| Best generator · seed — all 18 curves | **`np.random.default_rng(7)`** |
| \|r\| (second difference vs. stream) | **0.899 – 0.951** |
| Wrong-seed \|r\| (best of 50 other gen/seed pairs) | 0.542 – 0.633 |
| Residual ratio (wrong seed ÷ seed 7) | **4.0× – 8.9×** |
| Best offsets, in drawing order | 101, 202, 303 · 505, 606, 707 · 909, 1010, 1111 · 1313, 1414, 1515 · 1717, 1818, 1919 · 2121, 2222, 2323 |

The offsets are **consecutive blocks of one stream**: within a method the three seed runs are blocks k, k+1, k+2 (stride 101 = curve length); between methods the stride is 404 = 4 × 101, i.e. the stream advances by one extra block per method. `rng_scan.py` detects this automatically and reports it as *structural corroboration*:

```
default_rng(7): 18 curves, offsets 101..2323, block strides = [1.0, 2.0] x curve length
```

### 4.2 The 6 bold "mean" curves

| Statistic | Value |
|---|---|
| Best seed | `default_rng(7)` for all 6, but weakly |
| \|r\| | 0.591 – 0.671 |
| Offsets | 3, 407, 806, 1209, 1619, 2017 |

The bold lines correlate far less with the stream than the faint lines do, and their offsets sit ≈3 draws after each method's first block start (0, 404, 808, 1212, 1616, 2020). This is the pattern SRI describes: the bold line is drawn **first** from a hard-coded trend (with, for ORPO, a hand-set step-up at step 20) and then `rng(7)` noise is added to synthesise the three "runs" around it — so the bold lines are *not* the mean of the faint lines and are *not* pure RNG output either. We did not re-derive the hard-coded trend; the lower |r| is consistent with it but does not by itself prove it.

### 4.3 What we did *not* achieve

| SRI's claim | Our result | Gap |
|---|---|---|
| All 2,424 points reproduce **exactly** from one `default_rng(7)` script | 18 faint curves match at \|r\| ≈ 0.92 on second differences; exact per-point reconstruction **not** achieved | SRI fit the full script (trend + noise envelope + hard-coded ORPO rise). A generic scanner without the script's functional form leaves a residual: the second-difference amplitude decays from ≈16.5 (steps 4–8) to ≈5.3 (steps 93–97), i.e. the noise has a shrinking envelope, which an unweighted correlation does not model. A joint fit `c0 + c1·(1 − e^{−t/τ}) + a·e^{−t/τn}·z` reduced RMS from 13.8 pt to 2.4 pt but the residual autocorrelation (0.62) shows a remaining structural trend we did not model. |
| Wrong seed is 13,000,000× worse | Wrong seed is **4–9×** worse in our metric | SRI's ratio is on an exact-fit residual (≈0 vs ≈ε); ours is on 1 − \|r\|, which saturates. The ratios are not comparable; both point the same way. |

**Honest summary**: our generic scanner independently confirms that (i) the figure has exactly 24 × 101 vertices, (ii) the 18 faint curves are consecutive blocks of a single `default_rng(7)` stream at |r| ≈ 0.92 against ≤ 0.63 for every wrong seed, and (iii) the 6 bold lines are not drawn from the same process as the faint ones. We did **not** reproduce SRI's exact reconstruction; readers who need the exact number should use SRI's published script, not ours.

## 5. Benign explanations considered (and what we checked)

| Benign explanation | Checked? | Result |
|---|---|---|
| The figure is labelled schematic / illustrative | yes | Caption (p. 9): "Figure 4: Comparison of agent policy optimization algorithms. All runs start from Qwen3-8B and train for 100 RL steps…" — no "illustrative" / "schematic" wording. Text (p. 8–9) calls it "Training Dynamics" evidence for ORPO's stability. |
| Smoothed real data happens to correlate with a seeded stream | partially | Moving-average smoothing of the stream *lowers* |r|; 18/18 curves independently choosing the same seed with consecutive-block offsets is not a smoothing artefact. We did not run a full false-positive rate study on real training curves (see §6). |
| Different NumPy version → different stream | yes (implicitly) | PCG64 `default_rng` output is stable across NumPy versions since 1.17; a version mismatch would *destroy* the match, not create one. |
| arXiv v1 differs from the ICLR submission | not checked | OpenReview blocked our client (HTTP 403). SRI states the camera-ready is unchanged for this figure. **unchecked by us.** |

## 6. Limitations of this record

- Single paper, single page. Not a validation of `rng_scan.py`'s false-positive rate on genuine training curves — that study is still to be done (see [`docs/tools.md`](../../docs/tools.md) "Open problems").
- Seeds outside the scanned list would be missed; a seed of, say, 1234 would produce a `none`.
- Our thresholds (`exact` = 1 − |r| < 1e-3 **and** ratio > 100; `stream` = |r| > 0.95 **and** ratio > 100) are deliberately strict; on this file every curve is reported `none` by the per-curve verdict and only the **structural corroboration** block fires. That is the intended behaviour: the structure (same seed + consecutive blocks across 18 curves) is the evidence here, not any single r.
- `rng_scan.py` does not handle raster figures (PNG-in-PDF), clipped curves, or scatter plots where x is also random; it is a polyline scanner.

## 7. Reproducing this record

```bash
curl -L -o agent-reflex-v1.pdf https://arxiv.org/pdf/2610.17953v1
sha256sum agent-reflex-v1.pdf      # expect 4fff8821…de16c
python scripts/rng_scan.py agent-reflex-v1.pdf --pages 9 --min-pts 50 --json scan_p9.json
```

Expected: `24 stroked curves`, summary `exact=0 stream=0 none=24`, followed by the structural-corroboration block `default_rng(7): 18 curves, offsets 101..2323, block strides = [1.0, 2.0] x curve length`.

If the arXiv v1 link stops resolving (withdrawn papers are sometimes purged), the hash above identifies the file; request a copy via an issue.

## 8. Sources

- SRI Lab ETH Zurich, *Numerical Irregularities in ICLR 2027 Submissions*, case `#case-pIJ0FMoWhq` — <https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities#case-pIJ0FMoWhq>
- OpenReview forum pIJ0FMoWhq — <https://openreview.net/forum?id=pIJ0FMoWhq>
- Author statement (GitHub issue #9, RUC-NLPIR/Agent-Reflex) — <https://github.com/RUC-NLPIR/Agent-Reflex/issues/9>
- arXiv 2610.17953 abstract page (withdrawal record) — <https://arxiv.org/abs/2610.17953>
- Correction bundle referenced by SRI: `experiment_results_bundle.zip` in the same repository (not audited here)

---

*Record opened 2026-12-24. Corrections welcome via issue; include the command you ran.*
