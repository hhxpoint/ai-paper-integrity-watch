#!/usr/bin/env python3
"""
make_charts.py — generate the SVG charts shown on the repo homepage.

Design rules
------------
* stdlib only (no matplotlib): the output must be reproducible on any machine
  with Python 3.8+ and must render natively on GitHub (SVG in README).
* Every number plotted here is copied from a public, cited source. The data
  blocks below are the single source of truth; change a number only with a
  citation in the comment next to it.
* Charts describe *observations* (what matched what). They do not characterise
  intent — see DISCLAIMER.md.

Usage:  python scripts/make_charts.py            # writes docs/assets/charts/*.svg
        python scripts/make_charts.py --check    # exit 1 if any number fails its sanity assertion
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "assets" / "charts"

# ---------------------------------------------------------------------------
# Source: SRI Lab ETH Zurich, "Numerical Irregularities in ICLR 2027 Submissions"
# https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities (published 2026-12-18,
# figures as of 2026-12-22). Abbreviated "SRI" below.
# ---------------------------------------------------------------------------
SRC = "SRI Lab, ETH Zurich (2026-12-18, updated 2026-12-22)"

TOTAL_SUBMISSIONS = 42_705            # SRI: "We checked all 42,705 ICLR 2027 submissions"
FLAGGED_SUBMISSIONS = 263            # SRI: 232 findings on 263 submissions after AI triage
RNG_FLAGGED = 166                    # SRI: "166 of 263 automatically detected cases concern figures generated from random numbers"
SIGNIFICANT_FINDINGS = 57            # SRI: "We manually reviewed 57 findings that passed a significance review"
REMOVED_MINOR = 6                    # SRI: "removed 6 as minor or possibly accidental"
LISTED_CASES = 51                    # SRI: "present the remaining 51 individually"
CONFIRMED_TOTAL = 65                 # SRI headline: "significant numerical irregularities [in] 65 ICLR submissions"
ACCEPTED_CONFIRMED = 12              # SRI: "12 of which are accepted"
WITHDRAWN_AFTER_PUBLISH = 6          # SRI: "As of December 22, 2026, 6 submissions have been withdrawn after our reporting"

# Per-check flag counts (SRI FAQ "Submissions flagged per check")
PER_CHECK = [
    ("Text overlap (concurrent submissions)", 4_862),
    ("Image hashes", 1_869),
    ("Baseline differences", 1_586),
    ("Table-row matches", 1_491),
    ("Curve matches", 1_040),
    ("Random-number curves", 529),
    ("Table arithmetic", 175),
]

# Case-type split of the 51 individually listed cases (SRI tab bar: 35 / 3 / 4 / 9)
CASE_TYPES = [("Random numbers", 35), ("Duplicated submissions", 9), ("Manipulated scores", 4), ("Copied curves", 3)]

# Outcome status of the 51 listed cases (derived from the "Accepted/Rejected/Withdrawn/Desk Rejected"
# label on each SRI case card; the 12 accepted match the SRI headline count).
STATUS = [("Accepted", 12), ("Rejected", 15), ("Withdrawn (pre-audit)", 15), ("Desk rejected", 9)]

# Longitudinal rate, same detector, ICLR 2021-2027 (SRI text: "Up to 2025 ... about 1 to 2 papers per
# 1,000 papers. Since 2026, it has been about 7 to 9." Copied curves / edited baselines "remain rare").
# Midpoints are used for the line; the band shows the stated range. 2021-2024: no explicit per-year figure
# is given in text, only "up to 2025" — we therefore plot the 2021-2025 band as one stated range and do
# NOT invent per-year values.
RATE_YEARS = [2021, 2022, 2023, 2024, 2025, 2026, 2027]
RATE_RNG_MID = [1.5, 1.5, 1.5, 1.5, 1.5, 8.0, 8.0]   # midpoints of stated ranges; 2021-2025 = single stated band
RATE_RNG_LO = [1.0] * 5 + [7.0, 7.0]
RATE_RNG_HI = [2.0] * 5 + [9.0, 9.0]

# Seeds observed in the RNG cases (SRI case cards). Each entry: (label, seed, generator, case short name, #OR)
# Generators: G = np.random.default_rng, L = np.random.seed (legacy RandomState), R = np.random.RandomState
SEED_CASES = [
    ("Agent-Reflex", 7, "G", "#16789"),
    ("TRIAGE", 7, "G", "#40652"),
    ("AIS-Bench", 42, "L", "#39831"),
    ("BRIDGE", 42, "L", "#37930"),
    ("BRIDGE (Fig. 4d)", 24, "L", "#37930"),
    ("ENGRAM", 42, "L", "#18804"),
    ("TSADB (Fig. 2)", 1, "L", "#15879"),
    ("TSADB (Fig. 2)", 2, "L", "#15879"),
    ("TSADB (Fig. 2)", 3, "L", "#15879"),
    ("TSADB (Fig. 2)", 4, "L", "#15879"),
    ("TSADB (Fig. 9)", 7, "L", "#15879"),
    ("Privilege Distill.", 2027, "L", "#492"),
    ("Paper-to-Video", 42, "G", "#10491"),
    ("UNIT-MIB", 42, "L", "#11848"),
    ("LatentStream", 42, "L", "#8360"),
    ("Momentum (Fig. 4)", 11, "G", "#2647"),
    ("Momentum (Fig. 4)", 12, "G", "#2647"),
    ("Momentum (Fig. 4)", 13, "G", "#2647"),
    ("Momentum (Fig. 4)", 21, "G", "#2647"),
    ("Momentum (Fig. 4)", 22, "G", "#2647"),
    ("Momentum (Fig. 4)", 23, "G", "#2647"),
    ("Momentum (Fig. 2c)", 1, "G", "#2647"),
    ("Momentum (Fig. 2c)", 2, "G", "#2647"),
    ("Momentum (Fig. 6)", 31, "G", "#2647"),
    ("Momentum (Fig. 6)", 32, "G", "#2647"),
    ("DSE-GRPO", 42, "G", "#39796"),
    ("IBEC-MVC", 42, "L", "#20724"),
    ("IBEC-MVC", 24, "L", "#20724"),
    ("GENO", 42, "L", "#45151"),
    ("TRACE", 123, "R", "#18543"),
    ("MMSec-R1", 2026, "L", "#43948"),
    ("ASCT (Fig. 3)", 1, "G", "#20697"),
    ("ASCT (Fig. 3)", 2, "G", "#20697"),
    ("ASCT (Fig. 3)", 3, "G", "#20697"),
    ("ASCT (Fig. 3)", 4, "G", "#20697"),
    ("ASCT (Fig. 5)", 7, "G", "#20697"),
    ("ASCT (Fig. 5)", 8, "G", "#20697"),
    ("ASCT (Fig. 5)", 9, "G", "#20697"),
    ("CUDAPerf", 42, "L", "#52314"),
    ("SCPO", 908, "G", "#42334"),
    ("IG-Search", 0, "L", "#42861"),
    ("IG-Search (Fig. 9)", 10, "L", "#42861"),
    ("IG-Search (Fig. 9)", 20, "L", "#42861"),
    ("GGRP", 0, "L", "#13160"),
    ("SR-PPO (v1)", 11, "G", "#27449"),
    ("SR-PPO (rev.)", 7, "G", "#27449"),
    ("Physio-DPO", 42, "L", "#21292"),
    ("PACT", 31, "G", "#11502"),
    ("OP-FRS", 2027, "G", "#14082"),
    ("BranchFence", 42, "L", "#18384"),
    ("TRAQ", 7, "G", "#29246"),
    ("GSPS", 42, "L", "#9093"),
    ("OP-GRPO (7)", 7, "G", "#1652"),
    ("OP-GRPO (42)", 42, "G", "#1652"),
    ("EI-MARL", 1, "G", "#24228"),
    ("EI-MARL", 2, "G", "#24228"),
    ("EI-MARL", 3, "G", "#24228"),
    ("EI-MARL", 4, "G", "#24228"),
    ("EI-MARL", 5, "G", "#24228"),
    ("TaCo", 42, "R", "#4748"),
    ("TaCo", 100, "R", "#4748"),
    ("TaCo", 200, "R", "#4748"),
    ("TempoRoute", 7, "L", "#18519"),
    ("MORL", 7, "G", "#16787"),
    ("InfoAno", 42, "L", "#31980"),
    ("EVR (Fig. 5b)", 43, "G", "#42565"),
    ("EVR (Fig. 10)", 44, "G", "#42565"),
]

# ---------------------------------------------------------------------------
# palette — colour-blind safe (Okabe-Ito), works on light & dark GitHub
# ---------------------------------------------------------------------------
C = {
    "blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "verm": "#D55E00",
    "purple": "#CC79A7", "sky": "#56B4E9", "yellow": "#F0E442", "grey": "#7F7F7F",
}
GEN_COLOR = {"G": C["blue"], "L": C["orange"], "R": C["green"]}
GEN_NAME = {"G": "default_rng (Generator)", "L": "np.random.seed (legacy)", "R": "RandomState(seed)"}

W = 880
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

# Two explicit colour sets instead of `currentColor`: GitHub renders README SVGs via <img>,
# which is an isolated document where currentColor does not inherit the theme. We emit a light and
# a dark file per chart and switch with the GitHub-native <picture><source media=...> pattern.
THEME = {
    "light": {"fg": "#1f2328", "grey": "#656d76", "bg": "#ffffff"},
    "dark":  {"fg": "#e6edf3", "grey": "#9198a1", "bg": "#0d1117"},
}
_cur = {"fg": "#1f2328", "grey": "#7F7F7F", "bg": "#ffffff", "dark": False}


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(h: int, title: str) -> str:
    bg = _cur["bg"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
        f'role="img" aria-label="{esc(title)}" font-family="{FONT}">\n'
        f"<title>{esc(title)}</title>\n"
        f'<rect x="0" y="0" width="{W}" height="{h}" fill="{bg}"/>\n'
    )


def txt(x, y, s, size=13, anchor="start", fill=None, weight="normal", opacity=1.0):
    fill = fill or _cur["fg"]
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{fill}" font-weight="{weight}" opacity="{opacity}">{esc(s)}</text>')


def h1(y, s, sub=None):
    out = txt(40, y, s, 18, weight="bold")
    if sub:
        out += "\n" + txt(40, y + 22, sub, 12, fill=_cur["grey"])
    return out


def grid():
    return _cur["fg"]


def grey():
    return _cur["grey"]


def fmt(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------------------
# Chart 1 — audit funnel
# ---------------------------------------------------------------------------
def chart_funnel() -> str:
    h = 420
    rows = [
        ("ICLR 2027 submissions scanned", TOTAL_SUBMISSIONS, C["grey"]),
        ("Auto-flagged by ≥1 check (after AI triage)", FLAGGED_SUBMISSIONS, C["sky"]),
        ("Passed significance review (manual)", SIGNIFICANT_FINDINGS, C["blue"]),
        ("Listed individually (minor/accidental removed)", LISTED_CASES, C["verm"]),
    ]
    o = svg_open(h, "Audit funnel: 42,705 submissions to 51 individually listed cases")
    o += h1(46, "From 42,705 submissions to 51 listed cases",
            f"Counts per stage, SRI Lab audit of ICLR 2027 · {SRC}")
    top, barh, gap = 100, 44, 26
    maxw = W - 320
    for i, (label, v, col) in enumerate(rows):
        y = top + i * (barh + gap)
        w = max(6, maxw * (v / TOTAL_SUBMISSIONS))
        # Use sqrt scale visually so small bars remain visible; label with true count.
        w = max(6, maxw * math.sqrt(v / TOTAL_SUBMISSIONS))
        o += f'<rect x="40" y="{y}" width="{w:.1f}" height="{barh}" rx="4" fill="{col}" opacity="0.9"/>\n'
        o += txt(40 + w + 12, y + barh / 2 + 5, fmt(v), 15, weight="bold")
        o += txt(40, y - 6, label, 12, fill=grey())
    o += txt(40, h - 40, "Bar length uses a square-root scale so that small stages stay visible; labels show true counts.", 11, fill=grey())
    o += txt(40, h - 22, "Headline figure: 65 submissions with significant irregularities, 12 accepted. 166 of 263 flagged concern RNG-generated figures.", 11, fill=grey())
    o += "\n</svg>\n"
    return o


# ---------------------------------------------------------------------------
# Chart 2 — flags per check (horizontal bars)
# ---------------------------------------------------------------------------
def chart_per_check() -> str:
    h = 60 + len(PER_CHECK) * 34 + 60
    o = svg_open(h, "Submissions flagged per automated check")
    o += h1(46, "What tripped the automated checks", f"Flagged submissions per check (a paper can hit several) · {SRC}")
    maxv = max(v for _, v in PER_CHECK)
    x0, bw = 300, W - 300 - 80
    for i, (label, v) in enumerate(PER_CHECK):
        y = 100 + i * 34
        w = bw * v / maxv
        col = C["verm"] if "Random" in label else C["sky"]
        o += txt(x0 - 10, y + 16, label, 12, anchor="end")
        o += f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="22" rx="3" fill="{col}"/>\n'
        o += txt(x0 + w + 8, y + 16, fmt(v), 12, weight="bold")
    o += txt(40, h - 40, "~97% of flagged submissions were filtered out as false positives by AI triage", 11, fill=grey())
    o += txt(40, h - 22, "(shared benchmark tables, public baselines, LaTeX templates, coincidental matches). A flag is a lead, not a finding.", 11, fill=grey())
    o += "\n</svg>\n"
    return o


# ---------------------------------------------------------------------------
# Chart 3 — longitudinal rate 2021-2027
# ---------------------------------------------------------------------------
def chart_trend() -> str:
    h = 380
    o = svg_open(h, "Confirmed RNG-figure ICLR submissions per 1,000 papers, 2021-2027")
    o += h1(46, "RNG-as-results became ~5× more frequent in 2026",
            "Same detector, all ICLR submissions 2021–2027 · bands = stated ranges · " + SRC)
    L, R, T, B = 70, W - 40, 100, h - 70
    ymax = 10.0
    def X(i): return L + (R - L) * i / (len(RATE_YEARS) - 1)
    def Y(v): return B - (B - T) * v / ymax
    # grid
    for g in range(0, 11, 2):
        o += f'<line x1="{L}" y1="{Y(g):.1f}" x2="{R}" y2="{Y(g):.1f}" stroke="{grid()}" stroke-opacity="0.12"/>\n'
        o += txt(L - 10, Y(g) + 4, str(g), 11, anchor="end", fill=grey())
    for i, yr in enumerate(RATE_YEARS):
        o += txt(X(i), B + 20, str(yr), 12, anchor="middle", fill=grey())
    o += txt(40, T - 10, "per 1,000 submissions", 11, fill=grey())
    # band polygon
    pts_hi = " ".join(f"{X(i):.1f},{Y(RATE_RNG_HI[i]):.1f}" for i in range(len(RATE_YEARS)))
    pts_lo = " ".join(f"{X(i):.1f},{Y(RATE_RNG_LO[i]):.1f}" for i in reversed(range(len(RATE_YEARS))))
    o += f'<polygon points="{pts_hi} {pts_lo}" fill="{C["verm"]}" opacity="0.15"/>\n'
    # line
    pts = " ".join(f"{X(i):.1f},{Y(RATE_RNG_MID[i]):.1f}" for i in range(len(RATE_YEARS)))
    o += f'<polyline points="{pts}" fill="none" stroke="{C["verm"]}" stroke-width="3"/>\n'
    for i in range(len(RATE_YEARS)):
        o += f'<circle cx="{X(i):.1f}" cy="{Y(RATE_RNG_MID[i]):.1f}" r="4" fill="{C["verm"]}"/>\n'
    o += txt(X(2), Y(1.5) + 26, "2021–2025: ≈1–2 per 1,000 (one stated range; no per-year values published)", 12, anchor="middle", fill=C["verm"], weight="bold")
    o += txt(X(6) - 6, Y(9.0) - 14, "2026–2027: ≈7–9 per 1,000", 12, anchor="end", fill=C["verm"], weight="bold")
    o += txt(40, h - 40, "Copied curves and edited baselines stayed rare in every year — only random-number figures spiked.", 11, fill=grey())
    o += txt(40, h - 22, "The authors attribute the rise to LLM-assisted manuscript creation; this is their stated hypothesis, not an adjudicated finding.", 11, fill=grey())
    o += "\n</svg>\n"
    return o


# ---------------------------------------------------------------------------
# Chart 4 — case types (donut) + outcome status (stacked bar)
# ---------------------------------------------------------------------------
def chart_types_status() -> str:
    h = 380
    o = svg_open(h, "Case types and outcomes of the 51 individually listed ICLR 2027 cases")
    o += h1(46, "What the 51 listed cases are, and what happened to them", SRC)
    # donut
    cx, cy, r_out, r_in = 200, 200, 110, 62
    total = sum(v for _, v in CASE_TYPES)
    ang = -math.pi / 2
    cols = [C["verm"], C["purple"], C["blue"], C["green"]]
    for (label, v), col in zip(CASE_TYPES, cols):
        frac = v / total
        a0, a1 = ang, ang + 2 * math.pi * frac
        large = 1 if (a1 - a0) > math.pi else 0
        x0, y0 = cx + r_out * math.cos(a0), cy + r_out * math.sin(a0)
        x1, y1 = cx + r_out * math.cos(a1), cy + r_out * math.sin(a1)
        xi1, yi1 = cx + r_in * math.cos(a1), cy + r_in * math.sin(a1)
        xi0, yi0 = cx + r_in * math.cos(a0), cy + r_in * math.sin(a0)
        d = (f"M{x0:.1f},{y0:.1f} A{r_out},{r_out} 0 {large} 1 {x1:.1f},{y1:.1f} "
             f"L{xi1:.1f},{yi1:.1f} A{r_in},{r_in} 0 {large} 0 {xi0:.1f},{yi0:.1f} Z")
        o += f'<path d="{d}" fill="{col}"/>\n'
        ang = a1
    o += txt(cx, cy + 2, "51", 28, anchor="middle", weight="bold")
    o += txt(cx, cy + 22, "listed cases", 11, anchor="middle", fill=grey())
    for i, ((label, v), col) in enumerate(zip(CASE_TYPES, cols)):
        y = 110 + i * 26
        o += f'<rect x="350" y="{y - 11}" width="14" height="14" rx="2" fill="{col}"/>\n'
        o += txt(372, y, f"{label} — {v}", 13)
    o += txt(350, 112 + 4 * 26, "Random numbers = RNG output plotted as experimental results.", 11, fill=grey())
    # status stacked bar
    sx0, sx1, sy = 350, W - 40, 262
    o += txt(sx0, sy - 18, "Outcome of the 51 listed submissions (as labelled on each case)", 13, weight="bold")
    x = sx0
    scols = [C["green"], C["grey"], C["sky"], C["purple"]]
    for (label, v), col in zip(STATUS, scols):
        w = (sx1 - sx0) * v / total
        o += f'<rect x="{x:.1f}" y="{sy}" width="{w:.1f}" height="30" fill="{col}"/>\n'
        if w > 40:
            o += txt(x + w / 2, sy + 20, str(v), 13, anchor="middle", fill="#fff", weight="bold")
        x += w
    x = sx0
    widths = {"Accepted": 95, "Rejected": 85, "Withdrawn (pre-audit)": 160, "Desk rejected": 110}
    for (label, v), col in zip(STATUS, scols):
        o += f'<rect x="{x:.1f}" y="{sy + 42}" width="12" height="12" rx="2" fill="{col}"/>\n'
        o += txt(x + 17, sy + 52, f"{label} {v}", 10, fill=grey())
        x += widths[label]
    o += txt(40, h - 40, "Of the 12 accepted, 6 submissions had been withdrawn by 2026-12-22 after the audit was published", 11, fill=grey())
    o += txt(40, h - 26, "(SRI count; includes cases not among the 51). Outcome labels are the venue's decision, not a judgement about intent.", 11, fill=grey())
    o += "\n</svg>\n"
    return o


# ---------------------------------------------------------------------------
# Chart 5 — seed / generator distribution
# ---------------------------------------------------------------------------
def chart_seeds() -> str:
    from collections import Counter
    seedc = Counter(s for _, s, _, _ in SEED_CASES)
    genc = Counter(g for _, _, g, _ in SEED_CASES)
    seeds = sorted(seedc, key=lambda s: (-seedc[s], s))
    h = 60 + len(seeds) * 26 + 150
    o = svg_open(h, "Seeds and generators observed in the 35 random-number cases")
    o += h1(46, "Which seeds and generators show up", f"Each entry = one figure/stream in the 35 RNG cases ({len(SEED_CASES)} streams) · " + SRC)
    x0, bw = 90, W - 90 - 120
    maxv = max(seedc.values())
    for i, s in enumerate(seeds):
        y = 100 + i * 26
        w = bw * seedc[s] / maxv
        o += txt(x0 - 10, y + 15, str(s), 12, anchor="end")
        o += f'<rect x="{x0}" y="{y}" width="{max(w, 2):.1f}" height="18" rx="3" fill="{C["blue"]}"/>\n'
        o += txt(x0 + max(w, 2) + 8, y + 14, str(seedc[s]), 12, weight="bold")
    yb = 100 + len(seeds) * 26 + 20
    o += txt(40, yb, "Generator API:", 12, weight="bold")
    x = 150
    for g in ("L", "G", "R"):
        o += f'<rect x="{x}" y="{yb - 11}" width="12" height="12" rx="2" fill="{GEN_COLOR[g]}"/>\n'
        o += txt(x + 17, yb, f"{GEN_NAME[g]}: {genc[g]}", 12)
        x += 250
    o += txt(40, h - 40, "Counting unit is the stream, not the paper: one paper can use several seeds (e.g. one per curve) or one seed for every curve.", 11, fill=grey())
    o += txt(40, h - 22, "The prevalence of 42 and 7 reflects their popularity as defaults in example code — it is not itself evidence of anything.", 11, fill=grey())
    o += "\n</svg>\n"
    return o


# ---------------------------------------------------------------------------
# Chart 6 — evidence ladder (E1/E2/E3) × reproduction ladder (R1–R5)
# ---------------------------------------------------------------------------
def chart_ladder() -> str:
    h = 400
    o = svg_open(h, "Evidence levels E1-E3 and reproduction levels R1-R5")
    o += h1(46, "How this repo grades what it records",
            "Observation strength (E) is separate from reproduction outcome (R). Neither grades intent.")
    # E ladder
    o += txt(40, 100, "Evidence level of the observation", 14, weight="bold")
    e = [("E1", "Hard anomaly", "mathematically impossible, or exactly reproducible from a known process (e.g. RNG stream)", C["verm"]),
         ("E2", "Strong signal", "several independent anomalies coincide, or a reproduction failure that cannot be attributed to environment", C["orange"]),
         ("E3", "Risk point", "single anomaly with a plausible benign explanation not yet excluded", C["sky"])]
    for i, (k, t, d, col) in enumerate(e):
        y = 118 + i * 56
        o += f'<rect x="40" y="{y}" width="800" height="48" rx="6" fill="{col}" opacity="0.18"/>\n'
        o += f'<rect x="40" y="{y}" width="6" height="48" fill="{col}"/>\n'
        o += txt(60, y + 22, k, 16, weight="bold", fill=col)
        o += txt(100, y + 22, t, 14, weight="bold")
        o += txt(100, y + 40, d, 11, fill=grey())
    # R ladder
    o += txt(40, 312, "Reproduction outcome (for claims with released code)", 14, weight="bold")
    r = [("R1", "no code"), ("R2", "code, cannot run"), ("R3", "runs, results systematically lower"),
         ("R4", "runs, results within tolerance"), ("R5", "code itself is the evidence (hard-coded outputs)")]
    x = 40
    rcols = [C["grey"], C["grey"], C["orange"], C["green"], C["verm"]]
    for (k, t), col in zip(r, rcols):
        w = 160
        o += f'<rect x="{x}" y="326" width="{w - 6}" height="50" rx="6" fill="{col}" opacity="0.2"/>\n'
        o += txt(x + 10, 346, k, 14, weight="bold", fill=col)
        words = t.split(" ")
        line, lines = "", []
        for wd in words:
            if len(line) + len(wd) > 22:
                lines.append(line); line = ""
            line = (line + " " + wd).strip()
        lines.append(line)
        for j, ln in enumerate(lines[:2]):
            o += txt(x + 10, 362 + j * 12, ln, 10, fill=grey())
        x += w
    o += txt(40, h - 22, "A reproduction failure is never, by itself, recorded as misconduct. See docs/integrity-checklist.md §8.1.", 11, fill=grey())
    o += "\n</svg>\n"
    return o


# ---------------------------------------------------------------------------
CHARTS = {
    "funnel.svg": chart_funnel,
    "per_check.svg": chart_per_check,
    "trend.svg": chart_trend,
    "types_status.svg": chart_types_status,
    "seeds.svg": chart_seeds,
    "ladder.svg": chart_ladder,
}


def check() -> int:
    """Sanity assertions: the derived numbers must agree with the cited headline numbers."""
    problems = 0
    def need(cond, msg):
        nonlocal problems
        if not cond:
            print("CHECK FAIL:", msg); problems += 1
    need(sum(v for _, v in CASE_TYPES) == LISTED_CASES, "case types must sum to 51")
    need(sum(v for _, v in STATUS) == LISTED_CASES, "status must sum to 51")
    need(dict(STATUS)["Accepted"] == ACCEPTED_CONFIRMED, "accepted count must equal 12")
    need(len({c for _, _, _, c in SEED_CASES}) == 35, "seed table must cover exactly 35 distinct papers")
    need(sum(1 for _, _, _, c in SEED_CASES if c) >= 35, "seed table entries")
    need(RNG_FLAGGED <= FLAGGED_SUBMISSIONS, "RNG flagged subset of flagged")
    need(SIGNIFICANT_FINDINGS - REMOVED_MINOR == LISTED_CASES, "57 - 6 == 51")
    need(len(PER_CHECK) == 7, "seven checks")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    bad = check()
    if a.check:
        return 1 if bad else 0
    if bad:
        print("refusing to render charts with inconsistent data", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, fn in CHARTS.items():
        stem = name[:-4]
        for theme, cols in THEME.items():
            _cur.update(cols)
            _cur["dark"] = theme == "dark"
            suffix = "" if theme == "light" else "_dark"
            svg = fn()
            (OUT / f"{stem}{suffix}.svg").write_text(svg, encoding="utf-8")
            manifest[f"{stem}{suffix}.svg"] = hashlib.sha256(svg.encode("utf-8")).hexdigest()[:16]
    (OUT / "manifest.json").write_text(json.dumps({"source": SRC, "charts": manifest}, indent=1), encoding="utf-8")
    print(f"wrote {len(manifest)} chart files ({len(CHARTS)} charts x light/dark) to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
