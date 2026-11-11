# Running AI Job Search on Kiro (local, laptop)

This workspace already uses a multi-framework "thin-pointer" design (see
`AGENTS.md`). The Kiro layer here does not duplicate any logic — it points the
Kiro **crew** at the existing skills and profile.

## What's in `.kiro/`
- `steering/` — `product.md`, `tech.md`, `structure.md`: always-on project context
  (thin pointers to `CLAUDE.md` / `AGENTS.md`, no duplication).
- `agents/` — the crew (workspace custom agents):
  - **js-coach** — orchestrator; routes the pipeline and delegates to the others.
  - **js-scout** — searches portals (bun CLIs), ranks and shortlists roles.
  - **js-applier** — fit check + tailors & compiles CV/cover letter, verifies 1-page/ATS.
  - **js-interviewer** — interview & application-form prep.

Kiro auto-reads `AGENTS.md` and the `steering/` files. Agents load the task logic
via `skill://` / `file://` resources, so the skills stay the single source of truth.

---

## Migration to your laptop — step by step

### 1. Install Kiro
```bash
curl -fsSL https://cli.kiro.dev/install | bash        # Kiro CLI
# Kiro Crew (24/7 runner / dashboard): see https://kiro.dev/docs/crew/installation/
```

### 2. Copy this repo (local-only, nothing to git-clone from a remote)
From this machine, create a clean archive **excluding** build junk and
arch-specific installs (they get reinstalled on the laptop):
```bash
cd /home/pisergi/.workspace
tar --exclude='**/node_modules' \
    --exclude='**/*.aux' --exclude='**/*.log' --exclude='**/*.out' \
    --exclude='.git' \
    -czf ai-job-search.tgz ai-job-search
```
Move `ai-job-search.tgz` to the laptop and `tar -xzf ai-job-search.tgz`.

### 3. Recreate the toolchain on the laptop
```bash
# bun (portal search CLIs)
curl -fsSL https://bun.sh/install | bash

# TinyTeX (LaTeX: lualatex + xelatex) + required packages
# install TinyTeX per https://yihui.org/tinytex/ , then:
tlmgr install tex-gyre setspace fontawesome5 fontawesome6 moderncv

# Python helpers
pip install --user pypdf openpyxl
```
Make sure `~/.bun/bin` and the TinyTeX `bin/<arch>` dir are on `PATH`
(add to `~/.bash_profile` / `~/.zshrc`).

### 4. Reinstall the CLI deps (node_modules were excluded on purpose)
```bash
cd ai-job-search/.agents/skills/linkedin-search/cli && bun install
# repeat for any other portal under .agents/skills/*/cli you use
```

### 5. Repoint the output folder
The deliverable copy path (`/shared/user/.claude/job-applications/...`) only
exists on the Cloud Desktop. Pick a local folder and update it in
`CLAUDE.md` / `.claude/skills/job-application-assistant/05-cv-templates.md`.

### 6. Run it
```bash
cd ai-job-search
kiro-cli                 # then switch agent, e.g.  /agent js-coach
# or target one directly:  kiro-cli --agent js-applier
```
Quick smoke test: `kiro-cli --agent js-scout` → "daily search", and
`kiro-cli --agent js-applier` → paste a posting.

### 7. (optional) Global vs workspace, and Crew
- To reuse the crew across projects, copy `.kiro/agents/*.json` to `~/.kiro/agents/`.
- To run unattended (scheduled daily search), register js-scout/js-coach in Kiro
  **Crew** (`kirocrew`, config under `~/.kiro/crew/config.json`) — see
  https://kiro.dev/docs/crew/configuration/ .
- Gmail/Notion sync commands need MCP servers: set `includeMcpJson: true` on the
  agent and configure the servers per https://kiro.dev/docs/mcp/ .

## Notes / gotchas
- Models: the agents omit `model`, so Kiro's default applies. Set a specific one
  per agent (JSON `"model"` key) or in the Kiro dashboard if you prefer.
- If Kiro reports a legacy-profile error, run `/upgrade-agent` (these files are
  already V3-style with a `permissions` block, so it should not be needed).
- `job_search_tracker.csv` is not git-tracked and has no auto-backup — the crew
  backs it up before rewriting; keep that habit.
