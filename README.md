# 🔍 AI Paper Integrity Watch

**Tracking numerical irregularities, fabricated data, and AI-generated content in ML/AI conference papers — cases, tools, and detection methods.**

[English](README.md) | [简体中文](docs/README_zh.md)

> ⚠️ **Scope & stance**: This repository indexes **publicly reported** anomalies and aggregates **open-source** detection tools. We never allege fraud or misconduct ourselves. Verdicts belong to conference committees, institutions, journals, and retraction notices — we cite them, we don't issue them.

---

## Why this exists

In December 2026, the SRI Lab at ETH Zurich published an audit of **all 42,705 ICLR 2027 submissions**. Key findings ([source](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities)):

- **65 submissions** confirmed with significant numerical irregularities after manual review — **12 of them accepted**; at least 6 withdrawn within days of publication of the report.
- **35 papers** plotted randomly generated numbers as experimental results — curves reproducible *point-by-point* from `np.random.seed(42)`-style scripts.
- The rate of RNG-generated figures jumped from **~1–2 per 1,000 papers** (ICLR 2021–2025) to **~7–9 per 1,000** since 2026 — a timing correlation the authors attribute to LLM-assisted manuscript creation ("AutoResearch").
- A parallel effort by Dan Elton ([rngdetect](https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector)) scanned ~8M open-access papers on Europe PMC and found **419 papers** with strong anomaly evidence — including 20 in Nature and 168 in Nature Communications (per the [Blacklight project](https://blacklight.science), which separately flagged ~500 papers across 1M+ scanned).

This is not a one-off scandal. It is a **structural shift** in how bad papers get made — and, conveniently, how they get caught: vector-graphics curves in PDFs carry exact coordinates, and RNG streams leave computable fingerprints. Detection is now a scalable, reproducible process.

**This repo is built on one discipline: a finding is real only if a stranger with the PDF can repeat your exact check.**

---

## What's inside

| Path | Description |
|---|---|
| [`docs/integrity-checklist.md`](docs/integrity-checklist.md) | **Core asset.** A 10-module integrity-checking SOP (M1–M10) with a unified evidence-level system (E1 hard anomaly / E2 strong signal / E3 risk), reproduction-failure grading (R1–R5), benign-explanation gates, and standard author-question phrasing. Works as human SOP, LLM reviewer prompt, and community-issue template. |
| [`cases/`](cases/) | Case tracking. Timeline table of publicly reported anomalies in AI conference papers, with per-case deep-dive files. |
| [`cases/2026-12-iclr2027.md`](cases/2026-12-iclr2027.md) | Deep-dive: the ICLR 2027 audit — verified numbers, detection methodology (second-difference detrending + RNG stream matching), and what it means going forward. |
| [`docs/tools.md`](docs/tools.md) | Annotated catalog of 20+ open-source detection tools across 6 categories: RNG-fingerprint detection, all-in-one screeners, statistical forensics (GRIM/statcheck), AI-text detection, hallucinated-reference checkers, image forensics. |
| [`scripts/monitor_discussions.py`](scripts/monitor_discussions.py) | Read-only monitor that pulls new discussion signals (PubPeer comments, r/MachineLearning, Hacker News, GitHub repos) into a dated digest under `log/`. |
| [`docs/monitoring.md`](docs/monitoring.md) | How the daily monitoring works, how to run it, and how digests are structured. |

---

## The evidence-level system (how we classify)

Everything in this repo is graded. No exceptions.

| Level | Meaning | Example |
|---|---|---|
| **E1 — Hard anomaly** | Mathematically impossible, or a reproducible generation fingerprint | Average column doesn't match its own rows; a figure's curve coordinates reconstruct exactly from a fixed NumPy seed; baseline numbers silently lowered vs. the original publication |
| **E2 — Strong signal** | Multiple independent signals resonating, or failed reproduction that can't be blamed on environment | Main paper and appendix disagree on the same experiment; official code runs but lands systematically below reported numbers |
| **E3 — Risk signal** | Missing information, single-point oddity with common innocent explanations | No random seeds reported; suspiciously smooth loss curve |

**What we publish**: E1/E2 findings with reproduction steps and benign explanations ruled out.
**What we don't do**: call anyone a fraudster, speculate about intent, or host accusations without sources.

---

## Case tracker

Live table: [`cases/cases.md`](cases/cases.md). Snapshot (2026-12-24):

| Paper / ID | Venue | Status | Finding type | Source |
|---|---|---|---|---|
| Agent-Reflex (#16789) | ICLR 2027 | Accepted → public apology; under investigation | Fig 4(b): 24 curves / 2,424 points reconstructed from `default_rng(7)`; "mean line" hard-coded, not the mean of the thin lines | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| BRIDGE (#37930) | ICLR 2027 | Accepted → withdrawn | Residuals of 240 plotted points match fixed-seed RNG blocks to ~3e-5 | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| GEAR | ICLR 2027 | Accepted → reported | Training curves = TD-MPC2 (ICLR 2024) curves × 0.931; demo video frame-scaled from TD-MPC2's site; repo lacks training code for the two claimed benchmarks | [ETH SRI Lab / Niels Mündler thread](https://x.com) |
| HiKGR | ICLR 2027 | Accepted → reported | 13 of 108 baseline entries in the comparison table lowered vs. published baselines | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| Task-State Agents (#15879) | ICLR 2027 | Accepted → withdrawn | "AI silently replaced experimental results with random data" (authors' statement) | [ETH SRI Lab](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) |
| ~500 papers | Nature, Nat. Commun., PLOS ONE etc. | Flagged, under verification | Table/vector-figure data matching RNG streams (NumPy seed 42 etc.) | [Blacklight](https://blacklight.science), [rngdetect](https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector) |

Status vocabulary: `Reported` (publicly flagged) → `Responded` (author response exists) → `Withdrawn` / `Fixed` / `Investigating` / `Adjudicated` (committee/institution ruling — cited, never authored by us).

---

## Quick start

**If you want to check one paper right now** (no setup, ~30 min):

```bash
# 1. RNG-fingerprint scan of the PDF's vector figures & tables
pip install pdfplumber numpy
python scripts/rng_scan.py paper.pdf          # roadmap script; rngdetect below is the mature equivalent

# 2. One-shot 100-point audit: stats recomputation, citation check, AI-style, hidden-text injection
npx skills add MoyLab/scislop-scan             # or: git clone https://github.com/MoyLab/scislop-scan
python3 scripts/scan.py paper.pdf

# 3. Reference verification across 5 scholarly databases
pip install academic-refchecker
refchecker paper.pdf
```

**If you want to help monitor**:

```bash
pip install -r scripts/requirements.txt
python scripts/monitor_discussions.py --date today    # writes log/YYYY-MM-DD.md
```

**If you found something**: open an issue using the [Report Anomaly template](.github/ISSUE_TEMPLATE/report-anomaly.md). Your finding must include reproduction steps and benign explanations you've ruled out. New discoveries are best first published as an anonymous PubPeer comment — we index public content, we don't originate accusations.

---

## Community & updates

- **Daily monitoring**: an automated job scans discussion sources daily and drops a digest into `log/` (see [`docs/monitoring.md`](docs/monitoring.md)). Maintainer reviews and promotes E1/E2-worthy items into `cases/`.
- **Contributions welcome**: see [CONTRIBUTING.md](CONTRIBUTING.md) — note the wording rules (§措辞红线) are enforced; PRs adding checklist items must include a "common benign explanations" column.
- **Legal & ethics**: read [DISCLAIMER.md](DISCLAIMER.md). Summary: we track public records; we don't judge people; innocent-until-verified applies to every row of every table.

---

## Credits & sources

- [ETH Zurich SRI Lab — Numerical Irregularities in ICLR 2027 Submissions](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) (Mündler, Dekoninck, Vechev)
- [rngdetect / Metascience Observatory](https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector) (Dan Elton) · [Blacklight](https://blacklight.science) (Derik Kauffman)
- [PubPeer](https://pubpeer.com) · [Retraction Watch Database](https://retractionwatch.com) · [Problematic Paper Screener](https://www.irit.fr/~Guillaume.Cabanac/problematic-paper-screener) (Cabanac, Labbé, Magazinov)
- Methodology lineage: Bik (image forensics), Brown & Heathers (GRIM), Nuijten et al. (statcheck), Data Colada (statistical + metadata forensics)
- All tool authors listed in [`docs/tools.md`](docs/tools.md)

## License

Content: [CC BY 4.0](LICENSE). Code: [MIT](scripts/LICENSE-CODE).

---

*If this repo helps your reviewing or your research, a ⭐ helps others find it. If it helps you fix your own paper before submission — even better; that's the point.*
