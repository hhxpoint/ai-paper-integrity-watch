# Detection Tools Catalog

> Annotated, opinionated catalog of open-source tools for paper-integrity checking. Organized by what you're trying to catch. **All flags are signals for human review, never verdicts.** Last full pass: 2026-12-24. Incremental update 2026-12-25 (§1: added ai-gengtongxue).

Legend: ⭐ = our pick for that category. 🇨🇳 = good Chinese support. Local = runs fully offline.

---

## 1. RNG-fingerprint detection (the ICLR-2027-audit class)

Catches: figures/tables whose "experimental" data is actually a seeded random stream.

| Tool | What it does | Notes |
|---|---|---|
| ⭐ [rngdetect](https://github.com/The-Metascience-Observatory/metascience-observatory-rng-detector) (Dan Elton) | Scans tables, supplementary files, and PDF vector figures against NumPy/Python RNG streams. Validated at scale: 8M Europe PMC OA papers → 419 strong-evidence papers. Open by design so new RNGs/seeds/formats can be added. | The mature reference implementation. |
| [ai-gengtongxue](https://github.com/DEAlden/ai-gengtongxue) 🇨🇳 | Agent skill (Codex/Antigravity) + Python CLI inspired by the ETH SRI Lab methodology: table recomputation (means/ranks/fixed-offset column alignment), curve-seed recovery (fit template on early segment, compare tail against candidate RNGs), cross-paper table/figure/text overlap, and static (never-executed) code-vs-paper consistency checks. Emits offline HTML/MD/JSON report separating "recomputed / unverified leads / not obtained". README reports it reconstructs Agent-Reflex Fig. 4(b) from PDF coordinates (20/24 curves by default; 24/24 with `--onset 20:25`) and, on 64 publicly archived ICLR 2027 submissions, gives partial-match signals on 27/34 known random-number groups — detection/FP rates on independent samples not yet characterized. MIT. Python 3.12+, runs local/CLI-offline by default. | Created 2026-12-22 (46 ⭐ at last check 2026-12-25); active but young — README itself flags limits (scanned pages, complex formulas, curves may be missed). Read its README only; not yet run by us. |
| [Blacklight](https://blacklight.science) | Project that scanned 1M+ papers, flagged ~500 (Nature ×20, Nat. Commun. ×168). Site publishes findings + methodology. | Reports/tooling emphasis; check site for code availability. |
| ETH SRI Lab ICLR checker | The audit's own detector (curve extraction + second-difference detrending + stream matching). | **Not open-sourced as of 2026-12-24**; methodology fully documented in the [blog post](https://www.sri.inf.ethz.ch/blog/iclr2027-irregularities) — see our [deep dive](../cases/2026-12-iclr2027.md#5-detection-recipe-reproducible-per-eth-methodology) for the recipe. |

## 2. All-in-one screeners

Catches: everything at once, with graded scores — good first pass.

| Tool | What it does | Notes |
|---|---|---|
| ⭐ 🇨🇳 [scislop-scan](https://github.com/MoyLab/scislop-scan) | 100-point dual-track audit: empirical authenticity /60 (stats recomputation t/F/χ², GRIM, 4-source citation check incl. HAL, figure completeness) + writing naturalness /40 (LLM-style NDLD × math-fingerprint resonance), plus hidden-text/prompt-injection security gate. Benchmark: 1,284 submissions across ICLR/NeurIPS/CoRL/ICML/COLM/EMNLP/TMLR. MulanPSL-2.0. | Local-first, Chinese docs, agent-skill + CLI. `npx skills add MoyLab/scislop-scan`. |
| ⭐ [paper-inspector](https://github.com/RuntianWu/paper-inspector) | Paste a DOI → checks image duplication (Bik I–III), table value-run copying, RAND() traces, last-digit uniformity, statcheck/GRIM/GRIMMER/Carlisle, hallucinated references (OpenAlex+Crossref), hidden AI-reviewer prompts, retraction status, trial-registration issues. Optional AI investigator (any model incl. local Ollama), prompt-injection-safe by design. Local engine + native Mac app. | The broadest single-machine toolkit. |
| 🇨🇳 [Bio-Fraud Forensics](https://github.com/agentsope/SkillAlchemy) (agent skill) | Biomedical screening SOP as an agent skill: GRIM/statcheck/SPRITE/Benford + image forensics + Excel calcChain metadata forensics, with a mandatory benign-explanation gate and three-tier evidence language. | Methodology-first; biomedical scope but the discipline generalizes. |
| [paperdetective](https://github.com/Zensoro/paperdetective) | Agent: data fabrication (GRIM/SPRITE/Benford), image tampering (ELA/pHash), citation fraud, retraction flags, cross-paper duplication. Strict JSON reports with confidence scores. | Early-stage. |
| [SciFraudScan](https://github.com/kiwi0719/SciFraudScan) | GRIM/GRIMMER, p-value recomputation, duplication detection, digit preference, Carlisle baseline balance. | Screening triage only, per its own README. |
| [stats-sanity](https://github.com/himanshu5trpth/stats-sanity) | Audit tables, CIs, GRIM/GRIMMER integer-scale means, APA p-values for arithmetic mismatches and alpha-decision flips. | Small but focused. |

## 3. Statistical forensics (consistency tests — prove mathematical impossibility)

Catches: reported statistics that cannot follow from the reported N/mean/SD/test-statistic.

| Tool | Language | What it does |
|---|---|---|
| ⭐ [statcheck](https://github.com/MicheleNuijten/statcheck) ([web](https://statcheck.io)) | R | Parses APA-style NHST results (t/F/r/χ²/z + df), recomputes p, flags inconsistencies ("gross" = significance verdict flips). Prevalence study: ~half of psychology articles ≥1 inconsistency; ~1 in 8 gross. |
| ⭐ [scrutiny](https://github.com/lhdjung/scrutiny) | R (CRAN) | tidyverse-friendly GRIM / GRIMMER / DEBIT suite + duplicate analysis; `grim_map()` over data frames. |
| [pysprite](https://github.com/QuentinAndre/pysprite) / [rsprite2](https://lukaswallrich.github.io/rsprite2/) | Python / R | SPRITE: reconstruct plausible raw-data distributions from mean+SD+N; flags reconstructions forcing out-of-range values. |
| [CONFIRM](https://github.com/koridoesstuff/CONFIRM) | Python | GRIM-style automated consistency checker for RCT baseline tables; screens PMC trials at scale. |
| [verinum](https://github.com/TamimIshtiaque/verinum) | Python | Zero-dependency numeric integrity: GRIM, percentages, subgroup sums. |

Caveat (from the forensic literature, applies to all): consistency tests prove *inconsistency*, never intent; GRIMMER test-3 has a documented false-positive bug — don't rely on test-3-only failures; one-tailed tests and corrections trip statcheck — confirm by hand.

## 4. AI-generated text detection

Catches: LLM-written prose (limitations: probability classification, adversarially fragile, degraded <200 words).

| Tool | What it does | Notes |
|---|---|---|
| ⭐ 🇨🇳 [SlopTotal](https://github.com/pablocaeg/sloptotal) | "VirusTotal for AI text": 24 independent engines (RoBERTa/DeBERTa classifiers, Binoculars, Fast-DetectGPT, perplexity/burstiness) + calibrated meta-score. v1.4.0 Chinese model: AUC 0.984, 92% detection, 5% FP on held-out zh samples (DeepSeek/Qwen incl.). MIT, one Docker command, CPU-only, local. | Best open multi-engine option; every engine's raw score visible. |
| 🇨🇳 [Gx664/AIGC](https://github.com/Gx664/AIGC) | Drag-and-drop thesis AI-rate checker (PDF/DOCX/TXT): whole-doc percentage + paragraph-level highlight, 9 methods incl. SimpleAI-zh/GLTR/Fast-DetectGPT/DetectGPT/Binoculars. Windows desktop, fully offline. | Aimed at thesis self-check; privacy-first. |
| [Fast-DetectGPT](https://github.com/baoguangsheng/fast-detect-gpt) | ICLR 2024 conditional-probability-curvature method (340× faster than DetectGPT, ~75% error reduction). MIT. | Reference implementation; degraded on reasoning models (R1-class). |
| [Binoculars](https://github.com/ahans30/Binoculars) | ICML 2024 zero-shot dual-model perplexity-ratio detector. BSD-3. HF Space available. | Strong low-FPR operating point. |
| [DetectGPT](https://github.com/eric-mitchell/detect-gpt) | The original probability-curvature method. MIT. | Historical baseline. |
| [T-Detect](https://github.com/ResearAI/T-Detect) | 2025: Student-t tail-aware normalization on top of the score stack; better adversarial robustness (RAID benchmark). MIT. | Newer, promising. |
| [torturedcheck](https://github.com/giladfeldman/torturedcheck) | TypeScript lib detecting tortured phrases (machine-paraphrase artifacts: "counterfeit consciousness" = artificial intelligence). Bundles 7,942-pair PPS list, offline, zero deps. | Cheap, deterministic, great as a pre-filter. |
| [AITextJury](https://github.com/YiCQi/AITextJury) | Workbench running stylometry/perplexity/Fast-DetectGPT/Binoculars side-by-side with honest calibration on your own data. MIT, BYOK, local. | For detector evaluation rather than one-shot use. |

Field context: the [ai-patina survey](https://github.com/Rain13Sad/ai-patina/blob/main/docs/ai-text-detection-landscape.md) (Chinese) remains the best structured overview of the four-layer reliability stack (watermarks > process evidence > zero-shot > supervised).

## 5. Hallucinated / problematic reference checking

Catches: invented citations, DOI mismatches, retracted citations, hijacked journals.

| Tool | What it does | Notes |
|---|---|---|
| ⭐ [RefChecker / academic-refchecker](https://github.com/markrussinovich/refchecker) | Parses references (PDF/LaTeX/BibTeX/arXiv ID), cross-checks Semantic Scholar + OpenAlex + Crossref + DBLP + ACL Anthology, optional LLM web-search stage for stragglers. CLI + Web + desktop (macOS/Win/Linux) + API. Built by Mark Russinovich (Azure CTO). | The most comprehensive open option; LLM stage needs API key, DB stage does not. |
| [AEGIS Integrity](https://github.com/sunilgentyala/aegis) (`pip install aegis-integrity`) | Crossref DOI existence check + AI-text signals + self-plagiarism hints. AGPL-3.0, `--offline` mode, browser UI + Claude Code/Desktop integration. | Lightweight companion. |
| [Problematic Paper Screener](https://www.irit.fr/~Guillaume.Cabanac/problematic-paper-screener) | Continuous screening service (not a lib): tortured phrases, SCIgen/Mathgen, retracted citations, citejacked journals, problematic cell lines. Weekly CSV dumps mirrored at [problematic-paper-screener-backup](https://github.com/scienceverse/problematic-paper-screener-backup). | Use as data source; the [metacheck](https://github.com/scienceverse/metacheck) R package integrates the tortured-phrases module. |

## 6. Image forensics for scientific figures

Catches: duplicated panels (incl. flips/rotations/crops), clone regions, splice seams, noise inconsistencies, AI-generated images.

| Tool | What it does | Notes |
|---|---|---|
| ⭐ [copy-move-detection-keypoint](https://github.com/researchintegrity/copy-move-detection-keypoint) | SIFT/RootSIFT/VLFeat keypoint matching + MAGSAC++/RANSAC verification, within-image and cross-image, flip detection, masks + visualizations. AGPL-3.0. Purpose-built for scientific images. | |
| [ForenSight](https://github.com/ZakariaHibaoui2/image-forgery-detector) | Pure NumPy/Pillow: copy-move (DCT block voting), noise-floor inconsistency, texture-normalized ELA, EXIF; cautious fusion (two independent detectors required for a verdict). MIT. | Great teaching codebase; honest calibration story in README. |
| [Sherloq](https://github.com/GuidoBartoli/sherloq) | Full general-purpose image-forensics suite (ELA, luminance gradient, noise separation, …). | Used by actual integrity sleuths (e.g., Wjst's pulmonary-journal screening workflow). |
| [Forensic-Image-Analysis-Toolkit](https://github.com/CodeRafay/Forensic-Image-Analysis-Toolkit) | 12 published techniques in a Streamlit app: ELA, double-JPEG/JPEG ghosts, copy-move, PRNU, resampling, LSB, metadata/C2PA. | Reports per-test evidence, never a black-box verdict. |
| [CAT-Net](https://github.com/mjkwon2021/CAT-Net) | Compression-artifact-tracing network for splicing detection/localization. | Deep-learning class. |
| Commercial (for context, not open) | [Proofig](https://www.proofig.com) (Science's six journals; 99.4% precision claim; Octym whole-paper 26-check platform) · [ImageTwin](https://image-twin.net.cn) (中文界面, 5 free images/mo) | Know what the closed-state-of-the-art does so open tools can be benchmarked against it. |

---

## Picks by scenario

| You are… | Use |
|---|---|
| A reviewer with 30 minutes | `scislop-scan` full pass → `RefChecker` on the bibliography → eyeball M4-1/M4-2 items from the checklist on the main figures |
| An area chair triaging 40 papers | `scislop-scan` batch → read only flagged reports → request logs for anything E2+ |
| An author checking yourself before submission | `paper-inspector` (it's gentle and evidence-annotated) + SlopTotal on your own draft + RefChecker |
| A sleuth with a specific suspicion | checklist M1→M10 as SOP, `rngdetect` on the PDF, copy-move keypoint tool on figure panels, scrutiny/statcheck on the stats |
| Building automation | RefChecker (pip/API) + torturedcheck (TS lib) + rngdetect as the deterministic core; LLM stage optional and sandboxed |
