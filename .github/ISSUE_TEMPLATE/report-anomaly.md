---
name: Report an anomaly
about: Report a reproducible anomaly in a paper (public sources only)
title: '[CASE] <paper short name / OpenReview ID>'
labels: case-report
assignees: ''
---

<!-- Read CONTRIBUTING first. Banned: fraud/misconduct allegations, intent
     speculation. We record reproducible anomalies, not verdicts. -->

### Paper
- Title:
- OpenReview ID / DOI:
- Venue + Year:

### Claim(s) in question
<!-- List the specific claims affected. Do not review overall merit. -->

### Finding
- **Location** (Figure/Table/Section/Page):
- **Evidence level**: E1 | E2 | E3 (see docs/integrity-checklist.md §0.2)
- **Reproduction steps** (a stranger with the same PDF must be able to repeat these):
  1.
  2.
- **Observed result**:

### Benign explanations checked (REQUIRED)
<!-- What innocent causes did you rule out, and how? Write "unchecked" if you
     haven't checked — E3-only reports are fine but say so. -->
- [ ] Figure is a magnified inset of its parent panel? (checked / unchecked)
- [ ] JPEG re-compression / resolution artifacts? (checked / unchecked)
- [ ] Disclosed simulation / placeholder disclosed in caption? (checked / unchecked)
- [ ] Different split or preprocessing explains baseline number difference? (checked / unchecked)
- Other exclusions:

### Public sources
<!-- Links to existing public discussion (PubPeer / OpenReview / audit blog /
     committee notice). If this is your own new discovery, write "Self-checked"
     and strongly consider publishing an anonymous PubPeer comment first. -->

### Proposed tracker wording
<!-- One neutral sentence for cases/cases.md, e.g.:
     "Fig X curves reproduce from np.random.default_rng(7) to <1e-3 (E1)." -->
