# Contributing to AI Paper Integrity Watch

Thank you for helping make ML/AI publishing more honest — carefully. This project's credibility is its only asset, so the rules below are strict and enforced.

## The five hard rules (措辞红线)

1. **Reproducible or it doesn't exist.** A finding is publishable here only if a stranger with the same PDF/repo can repeat your exact check. Include: location (Fig/Table/Sec/page), reproduction steps, observed result, tool + version.
2. **Never allege fraud or misconduct.** We record anomalies, not verdicts. Banned words in all content: *fraud, fraudster, fabricated by, misconduct, cheating, dishonest* (when describing authors). Verdicts are quoted only from committees, institutions, journals, retraction notices — with links.
3. **Benign-explanation gate.** Every reported anomaly must list the innocent causes you checked and excluded ("Panel repeats parent figure's magnified inset — excluded", "JPEG re-compression artifacts — excluded because…"). Unchecked = say "unchecked".
4. **Cite public sources for every claim about other people.** No source, no row. New discoveries: publish first as a PubPeer comment (it's the community's established, protected channel), then link it here. We index; we don't originate accusations.
5. **Update within 48h of status changes.** Author responds → `Responded`. Withdrawn → `Withdrawn`. Committee rules → `Adjudicated` + quote. Stale rows are worse than absent rows.

## Evidence levels (mandatory on every finding)

- **E1 hard anomaly** — mathematically impossible or an exactly reproducible generation fingerprint (average column mismatch; RNG-stream reconstruction; baseline values lower than original publications without disclosure).
- **E2 strong signal** — ≥2 independent E3s resonating on one claim, or reproduction failure not attributable to environment (code runs, results systematically below report).
- **E3 risk signal** — missing info or single-point oddity with common benign explanations (no seeds; smooth curves).

E1/E2 with benign-explanations excluded → case tracker. E3-only → note in the case file, not the tracker table. See [`docs/integrity-checklist.md`](docs/integrity-checklist.md) §0.2 for full rules.

## What makes a good PR

- New checklist item (M*): include the five columns (method / anomaly criterion / evidence level / **common benign explanations** / tooling).
- New tool entry in `docs/tools.md`: you've actually run it or read its code — say which. Include license + repo activity signal (last commit).
- Case update: edit `cases/cases.md` row + update `Latest update` column; major new cases get a deep-dive file in `cases/`.
- Code: Python ≥3.10, type hints, no network calls in default paths (monitor script is the only exception), read-only by default.

## Code of conduct specifics for this repo

- No piling on authors. One factual thread per case; pile-on comments get deleted.
- No speculation about intent, nationality, or career stage — ever, including in issue comments.
- Corrections are welcome and fast-tracked; if we got something wrong, say so with evidence and we'll fix same-day.
- Dispute resolution: maintainer may lock threads that turn into trials-by-GitHub. Take substantive disputes to PubPeer or the venue's program committee.
