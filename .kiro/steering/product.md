---
inclusion: always
---

# Product — AI Job Search (Sergio Piqueras Raso)

Personal job-search workspace: find roles, evaluate fit, tailor CVs and cover
letters, track applications, and prepare for interviews. Personal use only — not
work. Local-only: no remote push target.

Canonical context (single source of truth — do not duplicate, read these):

- Candidate profile, contact, education, targets, verification checklist:
  #[[file:CLAUDE.md]]
- Multi-framework design + where everything lives: #[[file:AGENTS.md]]

All task logic (evaluate / scrape / rank / apply / interview / upskill) lives in
the skills under `.claude/skills/` and `.agents/skills/` and is loaded by the
agents in `.kiro/agents/`. Treat those skill files as authoritative.
