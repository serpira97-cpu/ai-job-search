---
inclusion: always
---

# Repo structure

```
ai-job-search/
├── AGENTS.md                      # multi-framework entry (Kiro auto-reads)
├── CLAUDE.md                      # candidate profile + verification checklist (source of truth)
├── cv/                            # LaTeX CVs; base template = cv/main_example.tex
│   └── main_<Company>_<Role>.tex  # one per application (lualatex)
├── cover_letters/                 # LaTeX cover letters (cover.cls, xelatex)
├── tools/                         # verify_pdf.py, daily_job_search.py, salary_lookup.py, ...
├── job_search_tracker.csv         # application tracker (NOT git-tracked; back up before rewrite)
├── .claude/skills/                # task logic — single source of truth
│   ├── job-application-assistant/ # 01-candidate .. 09-web-research methodology files
│   ├── job-scraper/               # /scrape orchestration
│   └── upskill/                   # skill-gap learning plan
├── .agents/skills/                # portal-search CLIs (agentskills.io format + bun CLI)
│   └── linkedin-search/ ...        # the one that works headless here
└── .kiro/                         # Kiro config (this migration)
    ├── steering/                  # product.md / tech.md / structure.md (always-on context)
    └── agents/                    # the crew: js-coach, js-scout, js-applier, js-interviewer
```

Output rule: every finished application is also copied to
`C:\Users\pisergi\Documents\job-applications\<Company>_<Role>\` as
`Sergio_Piqueras_CV.(pdf|tex)` and `Sergio_Piqueras_CL.(pdf|tex)` (create the
folder if missing). Older tracker rows still point to the Cloud Desktop path
`/shared/user/.claude/job-applications/...`; those files were not migrated.
