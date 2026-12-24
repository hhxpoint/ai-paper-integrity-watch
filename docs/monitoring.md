# Monitoring — How the Daily Digest Works

## What runs

`scripts/monitor_discussions.py` pulls public signals read-only:

| Source | Method | Needs key? |
|---|---|---|
| Hacker News | Algolia public search API | No |
| GitHub | Public repo search API | No |
| arXiv | Public Atom API | No |
| Reddit (optional flag) | Public JSON | No (often rate-limited) |
| PubPeer (optional flag) | Public search API | No |

Nothing is posted anywhere. The script only writes `log/YYYY-MM-DD.md`.

## Run it

```bash
pip install -r scripts/requirements.txt   # only stdlib actually required; file kept for future deps
python scripts/monitor_discussions.py --date today --days 2
python scripts/monitor_discussions.py --date today --include-reddit --pubpeer "10.1038/s41586-..."
```

## Digest structure

Each `log/YYYY-MM-DD.md` contains: HN stories table → GitHub new/updated tooling table → arXiv metascience papers → (optional) Reddit → (optional) PubPeer matches → a human triage checklist.

## Human workflow after each run

1. Skim digest; anything naming a specific paper → check the claim's original source (PubPeer thread, audit blog, committee notice).
2. E1/E2-grade findings → new row in `cases/cases.md` (with source link + evidence level + benign-exclusion note).
3. New tools that actually work → `docs/tools.md` (run them first).
4. Status changes on tracked cases → update within 48h per CONTRIBUTING.

## Scheduling

- Maintainer-side: any cron/Task Scheduler entry that runs the script daily and commits `log/` is fine (example crontab: `0 3 * * * cd /path/to/repo && python scripts/monitor_discussions.py --date today >> log/cron.out 2>&1 && git add log/ && git commit -m "digest $(date +\%F)"`).
- This repo's maintainer currently runs it via an external daily assistant task; digests land as dated files under `log/`.
