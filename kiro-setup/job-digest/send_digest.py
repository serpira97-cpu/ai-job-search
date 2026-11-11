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
    subject = f"Daily job digest {today} - top {n} new roles"
    log(f"digest ready: {n} roles -> {html_path}")

    if DRY:
        log("dry run: email not sent, seen_jobs.json restored")
        shutil.copy2(backup, SEEN)
        return 0

    ok, msg = send_email(CFG["to"], subject, html)
    if ok:
        log(f"email {msg} to {', '.join(CFG['to'])}: {subject}")
        (REPO / "daily_digests" / f".sent-{today}").touch()
        return 0
    log("ERROR email", msg, "- seen_jobs.json restored so these roles come back tomorrow")
    if backup.exists():
        shutil.copy2(backup, SEEN)
    return 2


if __name__ == "__main__":
    sys.exit(main())
