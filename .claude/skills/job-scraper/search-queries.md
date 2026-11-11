# Search Queries for Job Scraper

## Installed portal CLIs (primary for `/scrape`)

`/scrape` discovers every portal skill under `.agents/skills/*/SKILL.md` and runs its CLI first. Enabled country-agnostic CLIs: `linkedin-search` and `freehire-search`. The Danish demo portals ship **disabled** and are skipped (not relevant to this market). A Spanish board (e.g. InfoJobs) can be added with `/add-portal`. You do **not** need a matching `site:` line below for the CLIs to run.

The `site:` query templates in this file are the **WebSearch fallback** — for portals without a CLI, company career pages, or when a CLI fails.

**Language scope:** Sergio works in **Spanish (native)** and **English (fluent)**. Write every query category in both languages. A posting requiring a language not on that list, as a job condition, is excluded before scoring; a posting requiring a higher level than declared in a language he does work in is flagged, not excluded — see `04-job-evaluation.md`'s Language Gate.

## Search Sites

Primary:
- **linkedin.com/jobs** — LinkedIn job listings (also covered by the `linkedin-search` CLI). Primary channel. Filter by Spain, Seville, or Remote.
- **freehire** — covered by the `freehire-search` CLI.
- **infojobs.net** — Spain's largest general job board (scaffold a CLI with `/add-portal`; until then use `site:infojobs.net` fallback).
- **indeed.es** / **tecnoempleo.com** — additional Spanish boards (optional, `site:` fallback).

Secondary (company career pages via Google):
- Direct Google searches with `site:` filters for known target companies.

## Query Categories

Queries are grouped by priority and organized **by function, not job title**. Combine each with a location term: `Remote`, `Spain`, `España`, `Seville`, `Sevilla`, or `Madrid`.

### Priority 1: Operations & Strategy Management

Sergio's strongest and most desired direction — owning operations end-to-end with room to improve and automate.

```
site:linkedin.com/jobs "Operations Manager" Remote Spain
site:linkedin.com/jobs "Strategy Manager" OR "Operations Strategy" Sevilla OR Remote
site:linkedin.com/jobs "Business Operations Manager" Spain
site:infojobs.net "Responsable de Operaciones" Sevilla OR remoto
site:infojobs.net "Manager de Operaciones" OR "Gerente de Operaciones" España remoto
```

### Priority 2: E-commerce / Commercial (Channel, Key Account, Category)

Direct match to his Amazon marketplace and vendor/category experience.

```
site:linkedin.com/jobs "E-commerce Manager" OR "Channel Manager" Remote Spain
site:linkedin.com/jobs "Key Account Manager" OR "Category Manager" Sevilla OR Remote
site:linkedin.com/jobs "Vendor Manager" OR "Marketplace Manager" Spain
site:infojobs.net "Ecommerce Manager" OR "Responsable de Canal" Sevilla OR remoto
site:infojobs.net "Key Account Manager" OR "Category Manager" España remoto
```

### Priority 3: AI Program / Product / Automation

The technical-building side he loves — designing AI mechanisms and automation for teams.

```
site:linkedin.com/jobs "AI Program Manager" OR "AI Product Manager" Remote Spain
site:linkedin.com/jobs "Automation Lead" OR "AI Transformation" Remote
site:linkedin.com/jobs "AI Operations" OR "AI Adoption" Spain OR Remote
site:infojobs.net "Automatización" OR "Inteligencia Artificial" proyecto España remoto
```

### Priority 4: Broader Business Analyst / Consulting (wider net)

```
site:linkedin.com/jobs "Business Analyst" OR "Commercial Analyst" Remote Spain
site:linkedin.com/jobs "Strategy Consultant" OR "Operations Consultant" Sevilla OR Remote
site:infojobs.net "Analista de Negocio" OR "Consultor de Operaciones" Sevilla OR remoto
```

## Location Filter

When evaluating results, verify the job location fits Sergio's constraints:
- **Fully remote (Spain or EU)** — ideal
- **Seville** (on-site or hybrid) — acceptable (open to relocating)
- **Madrid** (current base, on-site/hybrid) — acceptable
- On-site/hybrid in any **other city requiring relocation** — too far (deal-breaker) unless the role is fully remote

## Language Filter

Working languages: Spanish (native), English (fluent). Apply `04-job-evaluation.md`'s Language Gate: a posting requiring a language not declared (as a job condition) is excluded; a posting requiring a higher level than declared in a language he works in is flagged, not excluded. Postings merely *written* in another language that don't require it on the job are fine.

## Date Filter

Only include jobs posted within the last 14 days, or with an application deadline not yet passed. If a posting date can't be determined, include it but flag as "date unknown".

## Adapting Queries

If the user specifies a focus area, select queries from the matching category and generate 2-3 custom queries for that focus. Example: `/scrape ecommerce` -> Priority 2 queries + custom e-commerce-specific queries.
