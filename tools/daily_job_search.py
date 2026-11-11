#!/usr/bin/env python3
"""Daily job digest for Sergio: run LinkedIn searches, dedupe against the tracker
and previously-seen jobs, rank by location fit + keyword fit, and write a dated
top-N Markdown digest. Auth-free (LinkedIn public jobs-guest endpoints via bun),
so it always produces the digest file even when Midway/email is down.

Usage: python3 tools/daily_job_search.py [--jobage N] [--top N]
"""
import json, subprocess, re, sys, datetime, os, pathlib

REPO = pathlib.Path(__file__).resolve().parent.parent
CLI = REPO / ".agents/skills/linkedin-search/cli/src/cli.ts"
TRACKER = REPO / "job_search_tracker.csv"
SEEN = REPO / "job_scraper/seen_jobs.json"
DIGEST_DIR = REPO / "daily_digests"

# (query, location, remote_mode|None)
QUERIES = [
    ("AI adoption", "Spain", None),
    ("AI transformation", "Spain", None),
    ("AI consultant", "Spain", None),
    ("GenAI", "Spain", None),
    ("process automation", "Spain", None),
    ("business analyst", "Spain", "remote"),
    ("operations manager", "Spain", "remote"),
    ("key account manager", "Spain", "remote"),
    ("category manager", "Spain", None),
    ("AI", "Seville, Andalusia, Spain", None),
]

# title keyword weights (fit signal)
KW = {
    "ai adoption": 6, "adoption": 4, "enablement": 5, "ai transformation": 6,
    "transformation": 3, "genai": 5, "generative ai": 5, "ai consultant": 6,
    "consultor": 4, "agent": 4, "agentic": 5, "automation": 4, "automatizaci": 4,
    "business analyst": 4, "analista": 3, "category manager": 5, "category": 3,
    "key account": 4, "account manager": 4, "operations": 3, "ecommerce": 3,
    "e-commerce": 3, "product manager": 3, "ai ": 3, " ai": 3, "artificial intelligence": 4,
}
# over-senior / off-target title penalties
NEG = {"director": -4, "principal": -4, "vp ": -5, "head of": -2, "intern": -6,
       "becario": -6, "engineer": -3, "ingeniero": -3, "developer": -4, "cloud": -2}

def loc_score(loc):
    l = loc.lower()
    if "remote" in l or l.strip() in ("spain", "españa"):
        return 6, "remote/Spain-wide?"
    if "sevill" in l or "seville" in l or "andalus" in l:
        return 6, "Seville/Andalusia"
    if "madrid" in l:
        return 4, "Madrid (hybrid ok if good)"
    if "barcelona" in l or "catalonia" in l or "cataluña" in l:
        return -3, "Barcelona (likely relocation)"
    return -1, "other city (check)"

def title_score(title):
    t = title.lower()
    s = sum(w for k, w in KW.items() if k in t)
    s += sum(w for k, w in NEG.items() if k in t)
    return s

def run_search(query, location, remote, jobage):
    cmd = ["bun", "run", str(CLI), "search", "-q", query, "-l", location,
           "--jobage", str(jobage), "--format", "json", "-n", "15"]
    if remote:
        cmd += ["--remote", remote]
    try:
        out = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, timeout=90)
        data = json.loads(out.stdout or "{}")
        return data.get("results", [])
    except Exception as e:
        print(f"  [warn] search '{query}' @ '{location}' failed: {e}", file=sys.stderr)
        return []

def load_exclusions():
    excl = set()
    # tracker source URLs -> extract trailing job id
    if TRACKER.exists():
        import csv
        for r in csv.DictReader(open(TRACKER, newline='', encoding='utf-8')):
            src = (r.get('source') or '')
            for m in re.findall(r'(\d{8,})', src):
                excl.add(m)
    # seen jobs
    if SEEN.exists():
        seen = json.load(open(SEEN)).get("seen", {})
        for url in seen:
            for m in re.findall(r'(\d{8,})', url):
                excl.add(m)
    return excl

def mark_seen(jobs):
    data = {"seen": {}}
    if SEEN.exists():
        data = json.load(open(SEEN))
    data.setdefault("seen", {})
    today = datetime.date.today().isoformat()
    for j in jobs:
        data["seen"][j["url"]] = {"title": j["title"], "company": j["company"],
            "url": j["url"], "location": j["location"], "first_seen": today,
            "deadline": None, "fit": None, "status": "digest", "portal": "linkedin-search",
            "source": "daily-digest"}
    json.dump(data, open(SEEN, "w"), ensure_ascii=False, indent=1)

def main():
    jobage = 2
    top = 10
    if "--jobage" in sys.argv: jobage = int(sys.argv[sys.argv.index("--jobage")+1])
    if "--top" in sys.argv: top = int(sys.argv[sys.argv.index("--top")+1])

    excl = load_exclusions()
    seen_ids = set()
    rows = []
    for q, loc, rem in QUERIES:
        for j in run_search(q, loc, rem, jobage):
            jid = j.get("id")
            if not jid or jid in excl or jid in seen_ids:
                continue
            seen_ids.add(jid)
            ls, lnote = loc_score(j.get("location", ""))
            ts = title_score(j.get("title", ""))
            score = ls * 2 + ts
            rows.append({**j, "score": score, "loc_note": lnote})

    rows.sort(key=lambda r: r["score"], reverse=True)
    picks = rows[:top]

    date = datetime.date.today().isoformat()
    DIGEST_DIR.mkdir(exist_ok=True)
    path = DIGEST_DIR / f"{date}.md"
    lines = [f"# Daily job digest — {date}", "",
             f"Top {len(picks)} new roles (of {len(rows)} unique new postings, last {jobage} days), "
             "ranked by location + keyword fit. Already-tracked and previously-seen roles are excluded.",
             "", "_Location tags are LinkedIn's; confirm remote/hybrid from the posting text before trusting._", ""]
    for i, r in enumerate(picks, 1):
        lines.append(f"**{i}. {r['title']} — {r['company']}**  ")
        lines.append(f"{r['location']}  · _{r['loc_note']}_ · posted {r['date']} · fit score {r['score']}  ")
        lines.append(f"{r['url']}")
        lines.append("")
    if not picks:
        lines.append("_No new roles today after excluding tracked/seen postings._")
    text = "\n".join(lines)
    path.write_text(text, encoding="utf-8")

    # HTML email body (deterministic; the cron send-step transports this verbatim)
    import html as _html
    h = [f'<html><body style="font-family:Arial,Helvetica,sans-serif;font-size:14px;color:#222;line-height:1.5">',
         f'<h2 style="margin-bottom:4px">Daily job digest — {date}</h2>',
         f'<p style="margin-top:0;color:#555">Top {len(picks)} new roles (of {len(rows)} unique new postings, last {jobage} days), '
         'ranked by location + keyword fit. Roles already in your tracker or seen before are excluded. '
         "Reply telling me which ones you want and I'll tailor the CV + cover letter.</p>",
         '<p style="color:#888;font-size:12px"><em>Location tags are LinkedIn\'s — confirm remote/hybrid from the posting text before trusting.</em></p>',
         '<ol>']
    for r in picks:
        t = _html.escape(r['title']); c = _html.escape(r['company']); loc = _html.escape(r['location'])
        h.append(f'<li style="margin-bottom:10px"><b>{t} — {c}</b><br>{loc} · <em>{_html.escape(r["loc_note"])}</em> · '
                 f'posted {r["date"]} · fit {r["score"]}<br><a href="{r["url"]}">View posting</a></li>')
    if not picks:
        h.append('<li>No new roles today after excluding tracked/seen postings.</li>')
    h.append('</ol><p style="color:#555">Archived to ai-job-search/daily_digests/. — automated 10:00 digest</p></body></html>')
    (DIGEST_DIR / f"{date}.html").write_text("\n".join(h), encoding="utf-8")

    if picks:
        mark_seen(picks)
    print(str(path))
    print("---DIGEST-BELOW---")
    print(text)

if __name__ == "__main__":
    main()
