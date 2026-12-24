# Case Tracker — Publicly Reported Anomalies in AI Conference Papers

> **Status vocabulary**: `Reported` (publicly flagged by a citable source) → `Responded` (author response exists) → `Withdrawn` / `Fixed` / `Investigating` / `Adjudicated` (ruling by committee/institution — cited, never authored here).
> **Inclusion rule**: every row must cite a public source. No source, no row. Evidence level per [`docs/integrity-checklist.md`](../docs/integrity-checklist.md).

## ICLR 2027 (audit published 2026-12-18)

Source: [ETH Zurich SRI Lab — Numerical Irregularities in ICLR 2027 Submissions](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities). Aggregate: 42,705 submissions scanned; 263 auto-flagged; 65 manually confirmed with significant irregularities (12 accepted); 35 RNG-figure cases; ≥6 withdrawals within days.

| Paper / OpenReview ID | Status | Finding | Level | Finding type | First reported | Latest update |
|---|---|---|---|---|---|---|
| Agent-Reflex (#16789) | Accepted → public apology by first author; repo commit f494557 posted; formal committee decision pending | Fig 4(b) p.9: 24 curves / 2,424 plotted points reconstructed exactly from `np.random.default_rng(7)` (wrong seed → error ~1.3e7× larger); "bold mean line" hard-coded with a step-up at step 20, not the mean of the thin lines; claimed 208 GPU-hours per ORPO run | E1 | RNG figure + fabricated mean | 2026-12-18 | 2026-12-22 |
| BRIDGE (#37930) | Accepted → withdrawn after audit publication (authors: "AI-generated placeholder data not replaced") | Second-difference residuals of 240 plotted points match fixed-seed RNG blocks to ~3e-5; curves described as multi-seed online-adaptation runs | E1 | RNG figure | 2026-12-18 | 2026-12-22 |
| GEAR | Accepted → publicly reported; no author response visible at last check | Training curves = TD-MPC2 (Hansen et al., ICLR 2024) published curves × 0.931; multiple baseline curves copied/rescaled from prior publications; demo video frame-scaled/recolored from TD-MPC2 website; repo contains no training or eval code for the two claimed benchmarks; TD-MPC2 never cited | E1 | Copied curves × scaling + missing code | 2026-12-17 (Mündler thread) | 2026-12-22 |
| HiKGR | Accepted → publicly reported | 13 of 108 baseline entries in the main comparison table lowered vs. original publications (e.g., uniform −0.1 on an entry), making the proposed method rank higher | E1 | Manipulated baselines | 2026-12-18 | 2026-12-22 |
| Task-State Agents (#15879) | Accepted → withdrawn after audit publication (authors: "AI silently replaced experimental results with random data") | Random-data substitution in results figures | E1 | RNG figure | 2026-12-18 | 2026-12-22 |
| Privilege Distill., Verifiable P2V, UNIT-MIB, LatentStream, Momentum for Reasoning, DSE-GRPO, IBEC-MVC, GENOTRACE, MMSec-R1, ASCTCUDAPerf, SCPO, IG-Search, GGRPSR-PPO, Physio-DPOPACTOP-FRS, BranchFence, TRAQGSPSOP-GRPO, EI-MARL, TaCo, TempoRoute, MORLInfoAno, EVR, others (25 total) | Mixed: some accepted → withdrawn/reported, some rejected, one desk-rejected | Per-case findings listed in the SRI Lab post; types span RNG figures, copied curves, manipulated scores, duplicated submissions with result-row overlap | E1–E2 | Various | 2026-12-18 | 2026-12-22 |

## Journals flagged by RNG scans (2026-12 reports)

| Paper(s) | Venue | Status | Finding | Level | Finding type | First reported | Latest update |
|---|---|---|---|---|---|---|---|
| ~500 papers (batch) | Nature (20), Nature Communications (168), PLOS ONE (incl. a 2026-03 exercise-physiology paper with VO₂ scatter from RNG output), others | Flagged, verification pending; authors of the scans stress anomaly ≠ proven intent | Figure/table data point sequences match NumPy RNG streams (incl. seed 42) | E1 (fingerprint match) | RNG data in figures/tables | 2026-12 (Blacklight report; Dan Elton independent scan: 419 papers strong evidence across 8M OA articles) | 2026-12-22 |

## Historical context (pre-2026, for baseline rates)

| Case | Venue/Year | Finding | Level | Source |
|---|---|---|---|---|
| Gino behavioral-science papers (Data Colada investigations) | Multiple journals, 2021–2023 | Statistical + metadata forensics (Excel calcChain, uniformity tests, twin-detection via Monte Carlo); 4 papers retracted; civil suit Data Colada v. Gino dismissed on anti-SLAPP | Adjudicated (retractions) | datacolada.org/109, datacolada.org/98 |
| Wansink lab papers | Multiple journals, 2017–2019 | GRIM-test failures cascade → 15+ retractions | Adjudicated | Brown & Heathers 2017; Crossref retraction records |
| Paper-mill corpora (tortured phrases) | Various journals, 2021– | Problematic Paper Screener flags 10,000+; mass retractions ongoing | Reported/Adjudicated per case | PPS; Retraction Watch |

---

## Change log of this tracker

- 2026-12-24: Initial seeding from ETH SRI Lab audit + Blacklight/rngdetect reports. ICLR 2027 section: 6 batch rows (65 papers aggregated where individually listed cases are analogous; the 25-case "others" row will be split into individual rows as sources are re-verified one by one — slow is smooth).
