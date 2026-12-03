"""Hitachi watch for the daily job digest.

Queries Hitachi's public Workday job search (the backend of careers.hitachi.com/jobs)
for every posting located in Spain, keeps the ones that fit Sergio's profile
(business / strategy / ops-excellence / supply-chain / AI-adoption roles, not
engineering or field work) in a location he accepts (Madrid, Seville, remote or
home-based Spain, or a posting that says Remote: Yes), and returns them as an HTML
section. Every matching open role is listed every day; roles not seen in an earlier
successful send are tagged NEW.

Standard library only. Never raises: on any error it returns a short warning section,
so a Hitachi outage cannot stop the LinkedIn digest from going out.
"""
import html as _html
import json
import os
import pathlib
import subprocess
import re
import time
import urllib.request

BASE = "https://hitachi.wd1.myworkdayjobs.com/wday/cxs/hitachi/hitachi"
PUBLIC = "https://hitachi.wd1.myworkdayjobs.com/en-US/hitachi"
SPAIN = "bd34c524a6a04ae6915f5d96fa086199"  # Workday locationCountry id for Spain
SEEN_FILE = pathlib.Path(__file__).resolve().parent / "hitachi_seen.json"

# Title must contain one of these (case-insensitive) ...
INCLUDE = [
    "strateg", "transformation", "digitali", "operational excellence", "operational performance",
    "continuous improvement", "portfolio", "business analyst", "analyst", "supplier", "procurement",
    "purchasing", "sourcing", "buyer", "category", "vendor", "account manager", "account director",
    "sales manager", "business development", "commercial", " ai ", "ai ", "artificial intelligence",
    "genai", "automation lead", "adoption", "change manag", "program manager", "programme manager",
    "workstream", "pmo", "operations manager", "scm", "supply chain", "data & ai", "innovation",
]
# ... and none of these (engineering, field and site roles).
EXCLUDE = [
    "engineer", "ingenier", "technician", "técnico", "tecnico", "commissioning", "scada", "hse",
    "maintenance", "mantenimiento", "electrical", "mechanical", "field service", "design", "developer",
    "architect", "substation", "hvdc", "voltage", "power electronics", "ferroviari", "overhaul",
    "site ", "obra", "intern ", "internship", "apprentice", "early career", "trainee", "welder", "operator",
    "contract)", "months contract", "ftc",
]
GOOD_LOC = ["madrid", "sevill", "seville", "remote", "home based"]


_PS = ("$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[Text.Encoding]::UTF8; "
       "if ($env:HJ_BODY) { $r = Invoke-WebRequest -UseBasicParsing -Method Post -Uri $env:HJ_URL "
       "-ContentType 'application/json' -Body $env:HJ_BODY } "
       "else { $r = Invoke-WebRequest -UseBasicParsing -Uri $env:HJ_URL -Headers @{Accept='application/json'} }; "
       "[Console]::Out.Write($r.Content)")


def _http(url, body=None):
    """GET/POST JSON. Workday answers Python's TLS client with 429 since Nov 2026, while
    Windows' own client (PowerShell) still gets through, so fall back to PowerShell."""
    try:
        req = urllib.request.Request(url, data=body.encode() if body else None,
                                     method="POST" if body else "GET",
                                     headers={"Content-Type": "application/json", "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except Exception:
        env = {**os.environ, "HJ_URL": url, "HJ_BODY": body or ""}
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _PS],
                             capture_output=True, env=env, timeout=90)
        if out.returncode != 0:
            raise RuntimeError("PowerShell fallback failed: " + out.stderr.decode("utf-8", "replace")[-200:])
        return json.loads(out.stdout.decode("utf-8-sig"))


def _post(offset):
    body = json.dumps({"appliedFacets": {"locationCountry": [SPAIN]}, "limit": 20,
                       "offset": offset, "searchText": ""})
    return _http(BASE + "/jobs", body)


def _detail(path):
    return _http(BASE + path).get("jobPostingInfo", {})


def _title_fits(title):
    t = f" {title.lower()} "
    if any(x in t for x in EXCLUDE):
        return False
    return any(x in t for x in INCLUDE)


def fetch_matches():
    postings, seen_paths, offset, total = [], set(), 0, None
    while True:
        page = _post(offset)
        if total is None:
            total = page.get("total", 0)
        jobs = page.get("jobPostings") or []
        new = [j for j in jobs if j.get("externalPath") not in seen_paths]
        if not new:
            break
        for j in new:
            seen_paths.add(j.get("externalPath"))
        postings += new
        offset += 20
        if offset >= (total or 0) + 20:
            break
        time.sleep(0.3)

    matches = []
    for j in postings:
        if not _title_fits(j.get("title", "")):
            continue
        try:
            info = _detail(j["externalPath"])
        except Exception:
            info = {}
        time.sleep(0.3)
        locs = [info.get("location", "")] + list(info.get("additionalLocations") or [])
        locs = [l for l in locs if l] or [j.get("locationsText", "")]
        desc = re.sub(r"<[^>]+>", " ", info.get("jobDescription", ""))
        remote_yes = bool(re.search(r"Remote:\s*Yes", desc))
        loc_ok = remote_yes or any(g in l.lower() for l in locs for g in GOOD_LOC)
        if not loc_ok:
            continue
        matches.append({
            "id": info.get("jobReqId") or j.get("bulletFields", [""])[0],
            "title": info.get("title") or j.get("title"),
            "company": info.get("company", {}).get("name", "") if isinstance(info.get("company"), dict) else "",
            "locations": locs,
            "remote": "Remote: Yes" if remote_yes else (info.get("remoteType") or ""),
            "posted": info.get("startDate") or j.get("postedOn", ""),
            "url": PUBLIC + j["externalPath"],
        })
    matches.sort(key=lambda m: m.get("posted", ""), reverse=True)
    return total, len(postings), matches


def load_seen():
    try:
        return set(json.loads(SEEN_FILE.read_text(encoding="utf-8")))
    except Exception:
        return set()


def save_seen(ids):
    SEEN_FILE.write_text(json.dumps(sorted(ids), indent=0), encoding="utf-8")


def build_section():
    """Returns (html, markdown, new_count, all_ids). all_ids is None on failure."""
    try:
        total, spain, matches = fetch_matches()
    except Exception as e:
        msg = f"Hitachi search failed today ({type(e).__name__}: {str(e)[:150]}). It will retry tomorrow."
        return (f'<h3 style="margin-top:24px">Hitachi</h3><p style="color:#a00">{_html.escape(msg)}</p>',
                f"\n## Hitachi\n\n{msg}\n", 0, None)

    seen = load_seen()
    new_count = sum(1 for m in matches if m["id"] not in seen)
    head = (f'<h3 style="margin-top:24px;border-top:1px solid #ddd;padding-top:12px">Hitachi - '
            f'{len(matches)} matching open roles ({new_count} new)</h3>'
            f'<p style="margin-top:0;color:#555">From {spain} Hitachi postings in Spain on '
            f'careers.hitachi.com. Business, strategy, operations-excellence, supply-chain and AI roles in '
            f'Madrid, Seville or remote; engineering and field roles left out.</p>')
    md = [f"\n## Hitachi - {len(matches)} matching open roles ({new_count} new)\n"]
    if not matches:
        return head + "<p>No matching Hitachi roles today.</p>", "\n".join(md) + "\nNo matching roles today.\n", 0, set()
    items = []
    for m in matches:
        tag = '<b style="color:#c00">NEW</b> ' if m["id"] not in seen else ""
        loc = "; ".join(m["locations"][:4]) + (" ..." if len(m["locations"]) > 4 else "")
        extra = " - ".join(x for x in (m["company"], m["remote"], f"posted {m['posted']}") if x)
        items.append(f'<li style="margin-bottom:10px">{tag}<b>{_html.escape(m["title"])}</b><br>'
                     f'{_html.escape(loc)} - <em>{_html.escape(extra)}</em><br>'
                     f'<a href="{m["url"]}">View posting</a></li>')
        md.append(f"**{'NEW ' if m['id'] not in seen else ''}{m['title']}** - {loc} - {extra}  \n{m['url']}\n")
    return head + "<ol>" + "".join(items) + "</ol>", "\n".join(md), new_count, {m["id"] for m in matches} | seen


if __name__ == "__main__":
    h, md, n, ids = build_section()
    print(md)
