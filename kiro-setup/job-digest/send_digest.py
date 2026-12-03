"""Daily top-10 job digest: run ai-job-search/tools/daily_job_search.py and email the
HTML it writes, through the local aws-outlook-mcp (same transport as the NetPPM tasks).
No AI, no credits. If the email fails, seen_jobs.json is restored so tomorrow's run
offers the same roles again instead of silently dropping them.

usage: python -X utf8 send_digest.py [--dry-run]
"""
import datetime, json, pathlib, shutil, subprocess, sys, threading

HERE = pathlib.Path(__file__).resolve().parent
CFG = json.loads((HERE / "config.json").read_text(encoding="utf-8"))
REPO = pathlib.Path(CFG["repo"])
SEEN = REPO / "job_scraper" / "seen_jobs.json"
DRY = "--dry-run" in sys.argv


def log(*a):
    print(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


def send_email(to, subject, html):
    """One email_send call over MCP stdio. Returns (ok, message)."""
    p = subprocess.Popen(["aws-outlook-mcp.exe"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                         env={**__import__("os").environ, "OUTLOOK_MCP_ENABLE_WRITES": "true"})
    result = {}

    def reader():
        for line in p.stdout:
            try:
                m = json.loads(line)
            except ValueError:
                continue
            if m.get("id") == 2:
                result["msg"] = m
                return

    t = threading.Thread(target=reader, daemon=True)
    t.start()
    for msg in (
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                    "clientInfo": {"name": "job-digest", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "email_send", "arguments": {"to": to, "subject": subject, "body": html}}},
    ):
        p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()
    t.join(120)
    try:
        p.kill()
    except Exception:
        pass
    m = result.get("msg")
    if not m:
        return False, "no response from aws-outlook-mcp within 120s"
    if "error" in m:
        return False, "MCP error " + json.dumps(m["error"])[:300]
    text = (m.get("result", {}).get("content") or [{}])[0].get("text", "")
    if '"success":false' in text.replace(" ", ""):
        return False, "send failed " + text[:300]
    return True, "sent"


def main():
    backup = HERE / "seen_jobs.before-run.json"
    if SEEN.exists():
        shutil.copy2(SEEN, backup)

    cmd = [sys.executable, "-X", "utf8", str(REPO / "tools" / "daily_job_search.py"),
           "--top", str(CFG.get("top", 10)), "--jobage", str(CFG.get("jobage", 2))]
    run = subprocess.run(cmd, cwd=str(REPO), capture_output=True, text=True, encoding="utf-8", timeout=900)
    if run.returncode != 0:
        log("ERROR daily_job_search.py exit", run.returncode, run.stderr[-800:])
        if backup.exists():
            shutil.copy2(backup, SEEN)
        return 1
    if run.stderr.strip():
        log("search warnings:", run.stderr.strip()[-800:])

    today = datetime.date.today().isoformat()
    html_path = REPO / "daily_digests" / f"{today}.html"
    md_path = REPO / "daily_digests" / f"{today}.md"
    html = html_path.read_text(encoding="utf-8")
    # On the laptop nobody reads replies to this email; point to the crew instead.
    html = html.replace(
        "Reply telling me which ones you want and I'll tailor the CV + cover letter.",
        "Tell <b>Job Search Coach</b> in Kiro Crew which ones you want and it will tailor the CV + cover letter.")
    n = sum(1 for line in md_path.read_text(encoding="utf-8").splitlines() if line.startswith("**"))

    # Hitachi is a key target: its own section every day, outside the LinkedIn top 10.
    import hitachi
    h_html, h_md, h_new, h_ids = hitachi.build_section()
    html = html.replace("</ol><p style=\"color:#555\">Archived", "</ol>" + h_html + "<p style=\"color:#555\">Archived", 1) \
        if "</ol><p style=\"color:#555\">Archived" in html else html.replace("</body>", h_html + "</body>", 1)
    html_path.write_text(html, encoding="utf-8")
    with md_path.open("a", encoding="utf-8") as f:
        f.write(h_md)
    log(f"hitachi: {h_new} new" if h_ids is not None else "hitachi: search failed, warning included")

    # Outreach: who posted today's roles (no AI) + weekly AI list of hiring posts (last 7 days).
    import outreach
    extra_html, extra_md = "", ""
    for fn in (lambda: outreach.posters_section(md_path), lambda: outreach.hiring_posts_section(REPO)):
        try:
            h, m = fn()
        except Exception as e:
            h, m = "", ""
            log("outreach section failed:", e)
        extra_html += h
        extra_md += m
    if extra_html:
        html = html.replace("<p style=\"color:#555\">Archived", extra_html + "<p style=\"color:#555\">Archived", 1) \
            if "<p style=\"color:#555\">Archived" in html else html.replace("</body>", extra_html + "</body>", 1)
        html_path.write_text(html, encoding="utf-8")
        with md_path.open("a", encoding="utf-8") as f:
            f.write(extra_md)
    log("outreach sections added" if extra_html else "outreach: nothing to add")

    subject = f"Daily job digest {today} - top {n} new roles" + (f" + {h_new} new at Hitachi" if h_new else "")
    log(f"digest ready: {n} roles -> {html_path}")

    if DRY:
        log("dry run: email not sent, seen_jobs.json restored")
        shutil.copy2(backup, SEEN)
        return 0

    ok, msg = send_email(CFG["to"], subject, html)
    if ok:
        log(f"email {msg} to {', '.join(CFG['to'])}: {subject}")
        (REPO / "daily_digests" / f".sent-{today}").touch()
        if h_ids is not None:
            hitachi.save_seen(h_ids)  # only after a real send, so NEW tags are never lost
        return 0
    log("ERROR email", msg, "- seen_jobs.json restored so these roles come back tomorrow")
    if backup.exists():
        shutil.copy2(backup, SEEN)
    return 2


if __name__ == "__main__":
    sys.exit(main())
