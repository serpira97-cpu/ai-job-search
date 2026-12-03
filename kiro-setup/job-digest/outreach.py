"""Outreach sections for the daily job digest.

1) Who posted each role: for the LinkedIn roles in today's digest, read the public job page and,
   when LinkedIn shows the job poster (recruiter or hiring manager), list their name and profile
   link so Sergio can message them directly. No AI. Rate-limited, so one request every few seconds,
   with a PowerShell fallback (LinkedIn answers Python with 429 more often than Windows' client).

2) Hiring posts (last 7 days): LinkedIn posts from recruiters or team leads announcing they are
   hiring. Plain web search cannot filter LinkedIn posts, so a weekly Kiro Crew AI job writes them to
   ai-job-search/daily_digests/hiring_posts.md; this module only reads that file and includes it while
   it is less than 7 days old.

Never raises: any failure becomes a short note, so the digest always goes out.
"""
import datetime, html as _html, json, os, pathlib, re, subprocess, time, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9,es;q=0.8"}
GUEST = "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{}"
_PS = ("$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[Text.Encoding]::UTF8; "
       "$r = Invoke-WebRequest -UseBasicParsing -Uri $env:OU_URL -Headers @{'Accept-Language'='en-US'}; "
       "[Console]::Out.Write($r.Content)")


def _get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        time.sleep(4)
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _PS],
                             capture_output=True, env={**os.environ, "OU_URL": url}, timeout=60)
        if out.returncode != 0:
            raise RuntimeError("blocked")
        return out.stdout.decode("utf-8", "replace")


def _poster(job_id):
    c = _get(GUEST.format(job_id))
    m = re.search(r"message-the-recruiter(.*?)</section>", c, re.S)
    if not m:
        return None
    blk = m.group(1)
    name = re.search(r"base-main-card__title[^>]*>\s*(.*?)\s*<", blk, re.S)
    sub = re.search(r"base-main-card__subtitle[^>]*>\s*(.*?)\s*<", blk, re.S)
    link = re.search(r'href="(https://[a-z]{2,3}\.linkedin\.com/in/[^"?]+)', blk)
    if not name:
        return None
    return {"name": _html.unescape(name.group(1)).strip(),
            "headline": _html.unescape(sub.group(1)).strip() if sub else "",
            "url": link.group(1) if link else ""}


def posters_section(md_path):
    """Returns (html, md) listing who posted each of today's LinkedIn roles, when visible."""
    try:
        text = pathlib.Path(md_path).read_text(encoding="utf-8")
        roles = re.findall(r"\*\*\d+\.\s*(.+?)\*\*\s*\n.*?\n(https://\S*linkedin\.com/jobs/view/\S*?-(\d{9,}))", text)
    except Exception as e:
        roles = []
    found, failed = [], 0
    for title, url, jid in roles:
        try:
            p = _poster(jid)
        except Exception:
            failed += 1
            p = None
        if p:
            found.append((title.strip(), url, p))
        time.sleep(3)
    head = '<h3 style="margin-top:24px;border-top:1px solid #ddd;padding-top:12px">Who posted these roles</h3>'
    if not found:
        note = "LinkedIn did not show the person who posted any of today's roles." + (
            f" {failed} pages could not be read (LinkedIn rate limit)." if failed else "")
        return head + f'<p style="color:#555">{note}</p>', f"\n## Who posted these roles\n\n{note}\n"
    items, md = [], ["\n## Who posted these roles\n"]
    for title, url, p in found:
        who = f'<a href="{p["url"]}">{_html.escape(p["name"])}</a>' if p["url"] else _html.escape(p["name"])
        hl = f' - {_html.escape(p["headline"])}' if p["headline"] else ""
        items.append(f'<li style="margin-bottom:6px">{who}{hl}<br><span style="color:#555">posted '
                     f'<a href="{url}">{_html.escape(title)}</a></span></li>')
        md.append(f"- {p['name']}{(' - ' + p['headline']) if p['headline'] else ''}: {p['url']} (posted: {title})")
    tail = f'<p style="color:#888;font-size:12px">{failed} more pages could not be read (LinkedIn rate limit).</p>' if failed else ""
    intro = '<p style="margin-top:0;color:#555">You can message these people directly on LinkedIn.</p>'
    return head + intro + "<ul>" + "".join(items) + "</ul>" + tail, "\n".join(md) + "\n"


def hiring_posts_section(repo):
    """Includes daily_digests/hiring_posts.md (written weekly by the AI job) if under 7 days old."""
    f = pathlib.Path(repo) / "daily_digests" / "hiring_posts.md"
    head = '<h3 style="margin-top:24px;border-top:1px solid #ddd;padding-top:12px">Hiring posts from recruiters and team leads (last 7 days)</h3>'
    if not f.exists():
        return "", ""
    age = (datetime.datetime.now() - datetime.datetime.fromtimestamp(f.stat().st_mtime)).days
    if age >= 7:
        return "", ""
    lines = [l for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("- ")]
    if not lines:
        return head + '<p style="color:#555">No relevant hiring posts found this week.</p>', "\n## Hiring posts\n\nNone this week.\n"
    items = []
    for l in lines:
        s = _html.escape(l[2:])
        s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
        items.append(f'<li style="margin-bottom:8px">{s}</li>')
    return (head + '<p style="margin-top:0;color:#555">Found by the weekly AI search. Message the author directly.</p><ul>'
            + "".join(items) + "</ul>"), "\n## Hiring posts (last 7 days)\n\n" + "\n".join(lines) + "\n"
