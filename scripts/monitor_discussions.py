#!/usr/bin/env python3
"""monitor_discussions.py — daily read-only discussion monitor for ai-paper-integrity-watch.

Pulls new signals from public sources (no API keys required for default paths):
  - Hacker News (Algolia API, public)
  - GitHub (public search API: new integrity-related repos)
  - arXiv cs.SC / q-bio.QM metascience keyword hits via arXiv API (public)
  - PubPeer RSS feeds (public) for queried DOIs/titles — optional flag
Optionally Reddit r/MachineLearning via public JSON (may be rate-limited).

Output: log/YYYY-MM-DD.md — a dated digest. Read-only against all external
services; nothing is posted anywhere by this script.

Usage:
    python monitor_discussions.py --date today
    python monitor_discussions.py --date 2026-12-24
    python monitor_discussions.py --date today --include-reddit --pubpeer "10.1234/xyz"
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = REPO_ROOT / "log"
UA = "ai-paper-integrity-watch-monitor/0.2 (research-integrity index; read-only)"
TIMEOUT = 20
POLITE_DELAY = 2.5  # seconds between hits on the same API host (GitHub anon: 10 req/min)

# Relevance gate for GitHub results: require ≥1 positive keyword in name/desc,
# reject obvious false positives regardless.
GH_POSITIVE = (
    "integrity", "fabricat", "fraud", "statcheck", "grim", "retraction",
    "hallucin", "citation check", "refcheck", "paper mill", "tortured phrase",
    "aigc", "ai detection", "ai-text", "ai generated text", "llm detection",
    "paper inspect", "academic dishonest", "research ethics",
)
GH_NEGATIVE = (
    "honeypot", "android", "game", "blockchain", "nft", "crypto",
    "smart contract", "facebook", "instagram", "shopify", "woocommerce",
)


def _get(url: str, delay_host: str | None = None) -> bytes | None:
    """GET with UA + timeout. Returns None on any failure (never raises).
    If delay_host given, sleeps POLITE_DELAY before the request."""
    if delay_host:
        time.sleep(POLITE_DELAY)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.read()
    except Exception as exc:  # noqa: BLE001 — by design: monitoring must not crash
        print(f"  [warn] fetch failed: {url[:90]}… → {exc}", file=sys.stderr)
        return None


def _gh_relevant(item: dict) -> bool:
    blob = (item.get("full_name", "") + " " + (item.get("description") or "")).lower()
    if any(neg in blob for neg in GH_NEGATIVE):
        return False
    return any(pos in blob for pos in GH_POSITIVE)


def fetch_hn(days: int, limit: int = 40) -> list[dict]:
    """Hacker News stories matching integrity keywords in the last `days` days."""
    queries = [
        "paper fraud detection machine learning",
        "research integrity AI conference",
        "fabricated data ICLR OR NeurIPS OR ICML",
        "random number generator paper retraction",
        "AI generated paper detector",
    ]
    seen: dict[str, dict] = {}
    t0 = time.time() - days * 86400
    for q in queries:
        url = (
            "https://hn.algolia.com/api/v1/search_by_date?query="
            + urllib.parse.quote(q)
            + f"&tags=story&numericFilters=created_at_i>{int(t0)}&hitsPerPage={limit}"
        )
        raw = _get(url)
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        for hit in data.get("hits", []):
            oid = hit.get("objectID")
            if oid and oid not in seen:
                seen[oid] = {
                    "title": hit.get("title") or "",
                    "url": hit.get("url") or f"https://news.ycombinator.com/item?id={oid}",
                    "points": hit.get("points") or 0,
                    "comments": hit.get("num_comments") or 0,
                    "created": hit.get("created_at", ""),
                    "query": q,
                }
    return sorted(seen.values(), key=lambda x: -x["points"])


def fetch_github(days: int, limit: int = 30) -> list[dict]:
    """Recently created/updated GitHub repos matching integrity keywords.
    Uses GITHUB_TOKEN env var if present (raises anon rate limit 10/min → 30/min);
    otherwise falls back to a single combined query to stay under anon limits."""
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    queries = [
        "research integrity detector",
        "paper fraud OR fabrication detector",
        "AI generated text detector chinese",
        "statcheck OR GRIM-test",
        "citation hallucination checker",
    ]
    seen: dict[str, dict] = {}
    dstr = time.strftime("%Y-%m-%d", time.gmtime(time.time() - days * 86400))
    # anon: only 2 queries fit the 10 req/min budget with delays; with token: all
    queries = queries if token else queries[:2]
    for q in queries:
        url = (
            "https://api.github.com/search/repositories?q="
            + urllib.parse.quote(f"{q} created:>={dstr}")
            + f"&sort=updated&order=desc&per_page={limit}"
        )
        raw = _get(url, delay_host="api.github.com")
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        for item in data.get("items", []):
            full = item.get("full_name")
            if not full or full in seen:
                continue
            rec = {
                "repo": full,
                "desc": (item.get("description") or "")[:160],
                "stars": item.get("stargazers_count") or 0,
                "pushed": (item.get("pushed_at") or "")[:10],
                "url": item.get("html_url", ""),
            }
            if _gh_relevant(rec | {"full_name": full}):
                seen[full] = rec
    return sorted(seen.values(), key=lambda x: -x["stars"])


def fetch_arxiv(days: int, limit: int = 20) -> list[dict]:
    """arXiv abstracts mentioning metascience/fraud-detection keywords."""
    queries = [
        'all:"research integrity" AND all:"machine learning"',
        'all:"fabricated data" AND cat:cs.LG',
        'all:"machine generated text" AND all:detection',
        'all:"statistical inconsistency" AND all:p-values',
    ]
    seen: dict[str, dict] = {}
    for q in queries:
        url = (
            "http://export.arxiv.org/api/query?search_query="
            + urllib.parse.quote(q)
            + f"&sortBy=submittedDate&sortOrder=descending&max_results={limit}"
        )
        raw = _get(url, delay_host="export.arxiv.org")
        if not raw:
            continue
        text = raw.decode("utf-8", errors="replace")
        # minimal Atom parsing without external deps
        for entry in text.split("<entry>")[1:]:
            title = _between(entry, "<title>", "</title>")
            link = _between(entry, "<id>", "</id>")
            pub = _between(entry, "<published>", "</published>")
            summary = _between(entry, "<summary>", "</summary>")[:220].replace("\n", " ")
            if link and link not in seen:
                seen[link] = {"title": title, "url": link, "published": pub[:10], "summary": summary, "query": q}
    # keep only recent (soft window: min 14 days so weekly cadence venues still show)
    cutoff = time.strftime("%Y-%m-%d", time.gmtime(time.time() - max(days, 14) * 86400))
    return [e for e in seen.values() if e["published"] >= cutoff]


def fetch_reddit(limit: int = 25) -> list[dict]:
    """r/MachineLearning + r/science top recent posts on integrity topics (public JSON)."""
    out: list[dict] = []
    for sub in ("MachineLearning", "science"):
        url = f"https://www.reddit.com/r/{sub}/search.json?q=integrity%20OR%20fraud%20OR%20retracted&restrict_sr=1&sort=new&limit={limit}"
        raw = _get(url)
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        for child in data.get("data", {}).get("children", []):
            d = child.get("data", {})
            out.append(
                {
                    "subreddit": sub,
                    "title": d.get("title", ""),
                    "url": "https://www.reddit.com" + d.get("permalink", ""),
                    "score": d.get("score", 0),
                    "created": time.strftime("%Y-%m-%d", time.gmtime(d.get("created_utc", 0))),
                }
            )
    return out


def fetch_pubpeer(query: str) -> list[dict]:
    """PubPeer search API (public, gentle): returns entries matching a DOI/title."""
    url = "https://pubpeer.com/api/search?q=" + urllib.parse.quote(query)
    raw = _get(url)
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return []
    entries = data if isinstance(data, list) else data.get("results", [])
    out = []
    for e in entries[:10]:
        out.append(
            {
                "title": e.get("title", ""),
                "pubpeer_id": e.get("id") or e.get("publication_id", ""),
                "comments": e.get("n_comments", "?"),
                "url": f"https://pubpeer.com/publications/{e.get('id', '')}",
            }
        )
    return out


def _between(s: str, a: str, b: str) -> str:
    i = s.find(a)
    if i == -1:
        return ""
    j = s.find(b, i + len(a))
    return s[i + len(a) : j].strip() if j != -1 else ""


def render(date: dt.date, hn: list[dict], gh: list[dict], ax: list[dict],
           rd: list[dict], pp: list[dict], pp_query: str) -> str:
    lines = [
        f"# Daily Digest — {date.isoformat()}",
        "",
        f"Auto-generated by `scripts/monitor_discussions.py`. Read-only pull of public signals; ",
        f"review and promote E1/E2-worthy items into `cases/` per CONTRIBUTING rules.",
        "",
    ]
    lines += ["## Hacker News", ""]
    if hn:
        lines += ["| Points | Title | Link | Date |", "|---|---|---|---|"]
        for s in hn[:20]:
            t = s["title"][:110].replace("|", "/")
            lines.append(f"| {s['points']} | {t} | {s['url']} | {s['created'][:10]} |")
    else:
        lines += ["(no new matches / fetch failed — check stderr)"]
    lines += ["", "## GitHub — new/updated integrity tooling", ""]
    if gh:
        lines += ["| Stars | Repo | Description | Last push |", "|---|---|---|---|"]
        for r in gh[:20]:
            d = r["desc"].replace("|", "/")
            lines.append(f"| {r['stars']} | [{r['repo']}]({r['url']}) | {d} | {r['pushed']} |")
    else:
        lines += ["(no new matches / fetch failed)"]
    lines += ["", "## arXiv — metascience & detection papers", ""]
    if ax:
        for e in ax[:15]:
            lines.append(f"- {e['published']} — [{e['title']}]({e['url']})")
            lines.append(f"  > {e['summary']}…")
    else:
        lines += ["(no new matches / fetch failed)"]
    if rd:
        lines += ["", "## Reddit (r/MachineLearning, r/science)", ""]
        for p in rd[:15]:
            t = p["title"][:110].replace("|", "/")
            lines.append(f"- [{p['score']}] {p['created']} — {t} — {p['url']}")
    lines += ["", f"## PubPeer — query: `{pp_query}`", ""]
    if pp:
        for e in pp:
            lines.append(f"- [{e['title']}]({e['url']}) — {e['comments']} comments")
    else:
        lines += ["(no results / not queried)"]
    lines += [
        "",
        "## Triage checklist (for the human reviewer)",
        "",
        "- [ ] Any HN/Reddit thread about a specific paper? → verify claim source, open case row if E1/E2",
        "- [ ] New detection tools worth cataloging? → `docs/tools.md` (run before adding)",
        "- [ ] arXiv method papers improving detection? → note in roadmap",
        "- [ ] Status changes on tracked cases (withdrawn/responded)? → update `cases/cases.md` within 48h",
        "",
        "---",
        f"*Sources: HN Algolia, GitHub Search, arXiv API, Reddit public JSON, PubPeer search. ",
        f"All fetched read-only with a descriptive UA. Nothing posted.*",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Daily read-only integrity-signal monitor")
    ap.add_argument("--date", default="today", help="'today' or YYYY-MM-DD (digest filename)")
    ap.add_argument("--days", type=int, default=2, help="look-back window in days (default 2)")
    ap.add_argument("--include-reddit", action="store_true", help="also pull Reddit (often rate-limited)")
    ap.add_argument("--pubpeer", default="", help="PubPeer query (DOI/title/author)")
    args = ap.parse_args()

    date = dt.date.today() if args.date == "today" else dt.date.fromisoformat(args.date)
    LOG_DIR.mkdir(exist_ok=True)
    out_path = LOG_DIR / f"{date.isoformat()}.md"

    print(f"[monitor] pulling signals (look-back {args.days}d) → {out_path}")
    hn = fetch_hn(args.days)
    print(f"  HN: {len(hn)} stories")
    gh = fetch_github(args.days)
    print(f"  GitHub: {len(gh)} repos")
    ax = fetch_arxiv(max(args.days, 2))
    print(f"  arXiv: {len(ax)} entries")
    rd = fetch_reddit() if args.include_reddit else []
    pp = fetch_pubpeer(args.pubpeer) if args.pubpeer else []

    out_path.write_text(render(date, hn, gh, ax, rd, pp, args.pubpeer), encoding="utf-8")
    print(f"[monitor] digest written: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
