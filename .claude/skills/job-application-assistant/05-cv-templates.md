---
framework_version: 1.4.3
---

# CV Templates and Tailoring Guide

<!-- SETUP: Profile statements and section ordering are personalized by running /setup -->

## Template v2: Standard base CV (sans-serif, summary + impact sections) — CURRENT STANDARD

**As of 2026-12-01 this is the standard format for ALL applications** (Sergio's choice; it replaces
the 2026-10-16 serif template, kept as `cv/main_example_v1_serif.tex` for reference only).
Base file: `cv/main_example.tex`. Finished applications are saved to `C:\Users\pisergi\Documents\job-applications\<Company>_<Role>\Sergio_Piqueras_CV.pdf`.

Layout (do not change the preamble/macros):
- Sans-serif (Calibri, 10pt), centred bold caps letter-spaced name, one grey contact line (email | city | phone | LinkedIn).
- Section headings via `\sect{}`: bold caps, letter-spaced, full-width rule.
- **SUMMARY** paragraph (3-4 lines) — rewrite it for every role in the posting's language/keywords.
- **EXPERIENCE** via `\role{Company}{Location}{Title \textperiodcentered\ Area \textbar\ Team}{Mon YYYY - Mon YYYY}`, then `bul` bullets (impact first).
- **LEADERSHIP \& IMPACT** 3-row table (bold label | one line).
- **EDUCATION** and **CERTIFICATIONS** tables with a left date column; **SKILLSET** table with grey caps labels (`\lab{}`) — relabel rows to match the posting.

**Mandatory line (since 2026-12-02):** the first Amazon bullet that mentions the €150M+ portfolio must say the accounts grew **+28% YoY in FY25** (Spanish CVs: "las cuentas crecieron un +28% interanual en FY25").
Story bank for bullets: `C:\Users\pisergi\workplace\ai-job-search\documents\Loop_Stories_Sergio.xlsx`, sheet **"Sergio"** only (the "Manu" sheet is not his unless he confirms). Pick the stories that match the posting; don't name vendors. In the Cecotec C-Returns story €30MM is an *entitlement*, not a delivered result.
**Documents are English always** (CV and cover letter, every application — see CLAUDE.md).

**Output file:** `cv/main_<company>_<role>.tex`
**Compile with:** **lualatex** (`fontspec` + system Calibri; pdflatex will not work).
**Master reference:** `cv/main_example.tex` — the canonical base. **Build every targeted CV by copying
`main_example.tex` and reframing the summary, bullets and skillset rows to the JD. Do NOT change the layout/preamble.**
One-page levers for v2: geometry top/bottom (min 0.8/0.6cm), the `\vspace` inside `\sect`, `itemsep` in `bul`; then cut the lowest-relevance bullet.
The sections below describing `\entry`/`tight` and the `\leftskip` Skills block apply to the old v1 template only.

### Compile command

```bash
cd cv && lualatex -interaction=nonstopmode main_<company>_<role>.tex
```

Expected output: `Output written on main_<company>_<role>.pdf (1 page, ...)`. Any page count other
than 1 is a failure that must be fixed before presenting to the user (keep full content; tighten
spacing/margins first — see Page Budget below — and only trim the lowest-relevance line as a last resort).

### Writing rules (impact-first — from the Sareen/LinkedIn resume guide Sergio shared)

- **Every experience bullet opens with the quantified outcome + scope** (€, %, markets, products) — NOT the responsibility. Use past-tense result verbs ("Launched… 0→€10M", "Grew… +283% YoY", "Cut cost-to-serve by €30M"), not "Responsible for…/Lead…/Manage…" openers (a present-tense "Manage a €150M+ portfolio" first line is fine as the scope-setter).
- **Strategy over tools, metrics over buzzwords.** Mention AI tooling (Claude, Kiro, Amazon Quick) only by the business value it produced (e.g. "cut manual effort by up to 90%").
- Put the strongest role-relevant metrics high; tie scope to business value; align keywords to the JD.

## Document Structure

```latex
\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,top=1.1cm,bottom=1.0cm,left=1.7cm,right=1.7cm]{geometry}
\usepackage{fontspec}
\setmainfont{TeX Gyre Termes}          % Times New Roman equivalent; all black (Sergio's preference)
\usepackage{titlesec}
\usepackage{xcolor}
\usepackage[hidelinks]{hyperref}
\hypersetup{colorlinks=true, urlcolor=black, linkcolor=black}
\setlength{\parindent}{0pt}
\pagestyle{empty}

% Section: small-caps bold, full-width rule underneath
\titleformat{\section}{\normalsize\bfseries\scshape}{}{0pt}{}[\vspace{-7pt}\rule{\textwidth}{0.6pt}]
\titlespacing{\section}{0pt}{5pt}{3pt}

% Entry with left date column (#1 = dates, #2 = content). Note: the right side is a minipage,
% so an entry never splits mid-bullets across pages (no orphaned titles).
\newcommand{\entry}[2]{%
  \noindent
  \begin{minipage}[t]{0.125\textwidth}\raggedright\small\textbf{#1}\end{minipage}%
  \hfill
  \begin{minipage}[t]{0.855\textwidth}#2\end{minipage}\par\vspace{3pt}}

% Tight bullet list (base `list` env — enumitem is NOT installed in this TinyTeX)
\newenvironment{tight}{%
  \begin{list}{\textbullet}{%
    \setlength{\leftmargin}{1.4em}\setlength{\itemsep}{1.5pt}%
    \setlength{\topsep}{2pt}\setlength{\parsep}{0pt}\setlength{\itemindent}{0pt}}}%
  {\end{list}}

\begin{document}

\begin{center}
  {\LARGE\bfseries [FULL_NAME]}\\[4pt]
  [PHONE]\\
  \href{mailto:[EMAIL]}{[EMAIL]}\\
  \href{[LINKEDIN_URL]}{LinkedIn Profile}
\end{center}

\section*{Experience}
\entry{Aug 2022 - Present}{%        % date arg: SINGLE hyphen, never -- (ATS parses hyphen ranges)
\textbf{[Company]}\hfill\textbf{[Location]}\\
\textit{[Job Title]}
\begin{tight}
  \item [Impact-first bullet: outcome + metric + how].
\end{tight}}

\section*{Education}
\entry{2020 - 2022}{%
\textbf{[Institution]}\hfill\textbf{[Location]}\\
\textit{[Degree]}\\
[optional one-line description, e.g. thesis]}

\section*{Skills}
{\setlength{\leftskip}{0.145\textwidth}%   % flowing text (breakable), aligned under content column
\textbf{Key skills:} ...\par\vspace{3pt}
\textbf{Tools \& AI:} ... (Claude, Kiro, Amazon Quick) ...\par\vspace{3pt}
\textbf{Languages:} ...\par\vspace{3pt}
\textbf{Certifications:} ...\par}

\end{document}
```

Notes:
- **No profile/summary paragraph** — the base format goes straight into Experience (matches Sergio's base CV). Do the positioning in the opening bullets and Skills instead.
- **Skills must stay as flowing text** inside the `\leftskip` block, NOT wrapped in `\entry`/`minipage` — a minipage is unbreakable and gets pushed whole to a second page even when there is room; flowing text fills the remaining page-1 space.
- **Date fields take a single hyphen** (`2020 - 2022`), never `--`: `--` becomes an en-dash and some ATS parsers drop the range. Keep `--` for prose ranges (e.g. `€104--143k`, `5--10 partners`).

### Section headings must match the document language

English is the standard, so headings stay `Experience` / `Education` / `Skills`. Only if Sergio asks for
a Spanish CV on a specific role, translate the `\section*{...}` titles too (`Experiencia` / `Educaci\'on`
/ `Aptitudes`), not just the prose.

## Section-by-Section Tailoring

### Profile Statement / Elevator Pitch (Best Practice)
This is the most important section to customize. It appears right after `\makecvtitle`.

Write 5-7 lines that function as an "elevator pitch": a concise, compelling introduction explaining why you're qualified for *this specific role*. Focus on what the employer gains from hiring you.

When the role sits outside your home domain, **lead with the domain-transfer argument** - the one or two sentences connecting your background to their problem (e.g. wave physics to radar signal processing) belong in the profile statement's opening, not buried in the cover letter. It is the strongest card a domain-changer holds; play it first.

**Create 2-3 profile statement templates for your main role types:**

<!-- Tailor the specifics to each posting; these are starting points, not fixed text. -->

**For Operations & Strategy Manager roles:**
> Operations and strategy professional with 3+ years at Amazon owning end-to-end vendor and commercial operations across EU markets (€150MM+ revenue). Combines strong process-redesign and analytical skills with a track record of measurable results - scaling a category +283% YoY, cutting cost-to-serve by €30M+, and automating operational workflows to reduce manual effort by up to 90%. Thrives owning outcomes end-to-end with cross-functional support.

**For E-commerce Channel / Key Account / Category Manager roles:**
> E-commerce and category operator with deep Amazon marketplace experience managing €150MM+ in vendor revenue across Kitchen and appliances. Owned vendor negotiations, P&L analysis, catalog/A+ launches (200+ products), and promotional campaigns (€5.4M OPS, +446% YoY) across FR, IT and DE. Strong commercial judgment paired with a data-driven, automation-first approach to running a channel.

**For AI Program / Product / Automation roles:**
> Operator who builds. Led Amazon's AI4ME workstream as AI MDA Lead, designing and deploying internal AI agents (built with Claude and Claude Code) that automated end-to-end retail workflows and cut manual effort by up to 90%. Blends hands-on AI tooling and ETL pipeline building with the operational and commercial context to know which problems are worth automating - and the ownership to ship them.

Statements labeled *[Used for: <company>_<role>]* were extracted from archived application drafts by `/setup` Path A. They are **phrasing references, never fact sources**: when drafting from one, every factual claim still comes from `01-candidate-profile.md` - a past tailored draft does not vouch for its own accuracy.

### Core Competencies / Skills Section (Best Practice)
Reorder and emphasize based on the role. Use bold category labels.

List **5-7 key competencies** in bullet format, tailored to the specific job. For each competency, briefly explain how it adds value to the position.

Use the posting's own core term in the matching bullet's bold label when it truthfully applies - ATS and skim-reading hiring managers match literally, and "MLOps" in a heading outperforms a paraphrase like "ML Deployment".

### Education
- Always include your highest degrees
- For senior roles, keep education brief (dates and titles only)
- Include thesis topics when relevant to the target role

#### In-progress qualifications must say so explicitly

**A bare year range is not enough.** An entry reading `2025–2026`, seen partway through 2026, looks like a *finished* degree, because a reader skimming a CV treats a closed range as closed. A profile statement that says "currently completing…" does not fix it: the education entry is where a reader checks the credential, so it has to stand on its own.

State completion inside the entry itself:

```latex
\item{\cventry{2025--2026}{[Degree], [Field]}{[Institution]}{[Location]}{}{\vspace{1pt}
In progress, expected [Month Year]. [Relevant topics]
}}
```

Any consistent form works: `In progress, expected <Month Year>.` / `Expected completion <Month Year>.` / a date field of `2025–present`.

Claiming a credential not yet held is a factual misstatement, and it is the kind discovered at transcript or reference check rather than at interview. It costs nothing to prevent. The same applies to in-progress certifications and courses.

**Check for agreement:** for a current student, the profile statement, the education entry, and any availability or work-permit note must all give the same completion date. Contradiction between them is worse than any single version.

### Professional Experience
- Rewrite bullet points to emphasize aspects most relevant to the target role
- Use 4-6 bullets for most recent role, 3-4 for previous, 2-3 for older
- **Emphasize measurable results** where possible: "Reduced processing time by X%", "Model adopted by the team"

#### Check tenure against visible output

Before finalizing, look at each role the way a stranger will: **date span versus how much work is shown.** A two-year role represented by a single project reads as low output, whether or not that is fair. The reader cannot know what filled the time, so they guess, and the guess is unflattering.

This bites hardest on **career changers** (part of the tenure went into learning the new field), on **long-cycle work** (industrial deployment, clinical or regulatory projects, research — one delivery genuinely takes quarters), and on anyone whose employer kept them on a single account or product.

Three honest fixes, in order of preference:

1. **Surface more real work.** Ask what else the period contained. There are often real secondary projects, internal tooling, or support work that never reached the CV because it felt minor. Best fix when the material exists.
2. **Make the phases within the role explicit.** If the span genuinely had stages, say so — an initial period learning the domain or supporting the team, then ownership of the named work through to delivery. A phased arc reads as a growth curve; an undifferentiated multi-year block reads as stagnation.
3. **Name what made the cycle long.** Data collection from a live environment, validation with domain experts, deployment and iteration against real output. Reviewers who know the domain accept this immediately.

**Never** pad with invented projects, and **never** quietly shorten the employment dates so the ratio looks better. Both are discoverable, and both are worse than the perception problem being solved.

**Prepare the interview answer too.** If a long span against little visible output survives these fixes, the question is coming. The candidate needs a ready two-part answer — what actually filled the time, and what the outcome was — recorded in their interview prep rather than improvised in the room.

### Handling Employment Gaps (Best Practice)
If there is a gap in your employment history:
- The gap should be explained matter-of-factly if needed
- Describe how professional development continued during the gap
- Frame as deliberate skill-building and career repositioning

### Publications
- Include Google Scholar link if applicable
- Select 3-4 most relevant publications (not always all of them)
- For non-academic roles, keep brief

### Evidence Links
Wherever the CV names a verifiable artifact - a public project, a hackathon entry, a publication - carry its link (`\href`) so a reader can verify the claim in one click. A CV whose strongest claims are checkable reads as more credible everywhere else too.

### Honors and Awards
- Keep format brief, one line each

### References
- List 2-4 references with name, title, company, and contact
- End with: "More references are available upon request."
- **Do not attach reference letters** - employers typically contact references directly

### LaTeX Special Characters (important)

Postings and profile data arrive as plain text; the CV is LaTeX. Escape these wherever they land in body text - company names, achievement bullets, skill lists:

| Character | Write | Typical trigger |
|---|---|---|
| `&` | `\&` | company names: Bang \& Olufsen, Brüel \& Kjær, H\&M |
| `%` | `\%` | quantified achievements: "cut latency by 40\%" |
| `$` | `\$` | salary and cost figures |
| `#` | `\#` | "ranked \#1", C\# |
| `_` | `\_` | file names, code identifiers |
| `~` | `\textasciitilde{}` | URLs, "approx. 5 years" tildes |
| `^` | `\textasciicircum{}` | version strings, math |

Two failure modes deserve special care:

- **`%` fails silently.** An unescaped `%` starts a LaTeX comment: the compile succeeds with zero errors, and everything after the `%` on that line vanishes from the PDF. `Cut inference latency by 40% and saved DKK 2M annually` renders as "Cut inference latency by 40" - the bullet keeps its impressive-looking fragment and loses the actual result. Quantified achievement bullets are exactly where the guidance steers you ("use numbers where possible"), so check every `%` in every bullet before compiling.
- **`&` fails loudly** inside `\cventry` (alignment-tab errors, `Missing } inserted`). The compile loop catches it, but escape employer names up front rather than debugging the compile.

Related trap: a bullet whose text begins with a literal `[` must be braced - `\item {[text]}` - or LaTeX parses the bracketed text as `\item`'s optional label and renders it clipped off the left page edge with a clean compile. The example CV's placeholder bullets are braced for exactly this reason.

## Compile-and-Inspect Loop (MANDATORY)

After writing the CV and before presenting to the user, always compile and visually inspect the PDF. Iterate until the layout is clean. Workflow:

1. Run `lualatex -interaction=nonstopmode main_<company>_<role>.tex`
2. Check the output page count: must be exactly 1
3. Read the PDF via the Read tool and visually inspect both pages
4. Check for **orphaned entries**: a `\cventry` title line must never sit alone at the bottom of page 1 with its bullets on page 2

### Fixing common page-break problems (standard article template)

**No orphaned titles by design.** Each `\entry` wraps its content in a `minipage`, so a role's
title and bullets never split across a page break — the whole entry moves together. There is no
`\needspace`/`\cventry` to manage.

**Problem: the last section (usually Skills) jumps whole to page 2, leaving white space on page 1.**
This is the minipage-is-unbreakable trap. Keep **Skills as flowing text** in the `\leftskip` block
(as in `main_example.tex`), never inside `\entry`/`minipage`; flowing text fills the page-1 remainder.
If a single trailing line still spills, claw back space via the levers in Page Budget (margins,
`\entry` trailing `\vspace`, `\titlespacing`).

**Problem: content finishes early / feels thin.**
Restore the highest-relevance bullet previously cut, or relax the spacing — a CV that ends mid-page looks incomplete.

## ATS Parseability

Most employers run CVs through an ATS before a human sees them, and the ATS reads the PDF's embedded **text layer**, not the rendered page. A CV can pass visual inspection and still extract as garbage. After the layout passes the compile-and-inspect loop, verify the text layer:

```bash
python tools/verify_pdf.py cv/main_<company>_<role>.pdf --dump-text cv/main_<company>_<role>.txt
```

Extraction tries **pypdf** first (`pip install pypdf`, BSD license), then Poppler `pdftotext`. If a fallback still uses `pdftotext -layout`, it must also pass `-enc UTF-8`: Xpdf-based builds default to Latin-1, which makes every non-ASCII character in a perfectly good CV read back as a replacement character. If neither extractor is available, skip the mechanical check with a warning and rely on the visual PDF read for keyword coverage.

What to check in the extraction:

- **Contact details as literal text.** The stock template's fontawesome contact icons extract as glyph names (`MOBILE-ALT`, `Envelope`) - harmless noise, because the actual address and number are printed beside them. The failure mode is a contact detail carried *only* by an icon or a hyperlink (like the `LinkedIn` link text, whose URL is not in the text layer): invisible to an ATS. The email address must always appear as printed text.
- **No garbled output.** `(cid:NNN)` markers or `�` characters mean a font is embedded without a Unicode mapping - an ATS sees the same garbage. This shows up with unusual fonts in custom templates, not with the stock moderncv setup under lualatex.
- **Reading order.** The stock banking style is single-column, so extraction order matches visual order. Custom templates (via `/add-template`) with sidebars or multi-column layouts can interleave unrelated lines; if extraction order is scrambled, the user is trading ATS compatibility for looks and should be told.
- **Keyword coverage.** Match the posting's required/preferred terms against the extracted text, in the posting's language. Prefer the posting's exact term over a synonym when it is truthfully applicable - ATS matching is often literal. Never add a keyword the profile does not support.

### Date fields must be ASCII ranges (confirmed ATS import failure)

This one is worth knowing about because it fails **silently**. A CV that passes every other check in this section - clean extraction, no `(cid:)` markers, contact details intact, correct reading order - can still have its dates dropped on import. In a real Workday resume import, a CV built from this template lost the end date of a short contract role and failed to import **any** education entry at all, forcing manual re-entry. Nothing about the PDF or its text layer looked wrong.

Two independent causes, both easy to avoid:

1. **`--` in a `\cventry` date renders as an en-dash (U+2013), not a hyphen.** LaTeX ligatures `--` (two ASCII hyphens, U+002D) into a single en-dash glyph, so `2016--2024` reaches the PDF text layer as `2016<U+2013>2024`. Many parsers split date ranges only on an ASCII hyphen and see no range at all. Write the date argument with a **single hyphen**:

   ```latex
   \item{\cventry{2016-2024}{Role Title}{Organization}{Location}{}{...}}   % parses
   \item{\cventry{2016--2024}{Role Title}{Organization}{Location}{}{...}}  % en-dash, may not
   ```

   This applies to the **date argument only**. Keep `--` everywhere it is typographically correct in prose, for example a numeric range like `EUR 600k--1M`.

2. **A bare single year gives the parser no end date.** A short contract, mandate or internship written as `\cventry{2016}` imports as a start date with nothing to close it. Use an explicit range, with months where the role ran under a year:

   ```latex
   \item{\cventry{Mar 2016 - Jul 2016}{Contract Role}{Client}{Location}{}{...}}
   ```

   Where a genuine range exists, use it even when a single year would be factually accurate - a degree written `1995` is true but imports worse than `1992-1995`. Do not invent a start date you do not have; a lone graduation year is fine, just expect it to be typed in by hand.

**Add this to the step 5d checks**: after extracting the text layer, confirm every experience entry shows a start *and* an end separated by an ASCII hyphen. Because the failure is silent and invisible in the PDF, the candidate otherwise discovers it only while filling in the application form.

## Page Budget - Hard 1-Page Limit

The CV **must** fit on exactly 1 page when compiled. **Priority: keep the full content** - all experience bullets and interesting background - and compress typographically to make it fit. With the standard article template the levers (in order) are: (1) reduce `geometry` top/bottom margins (1.1cm/1.0cm already tight — can go to ~0.9cm); (2) reduce the `\vspace{3pt}` at the end of `\entry` and the `\titlespacing` before/after sections; (3) tighten the `tight` list `\itemsep`; (4) only as a last resort, trim the lowest-relevance line. Do not shrink the 11pt body font. The limits below are a fallback guide only:

| Section | Max budget |
|---------|-----------|
| Profile statement | 2-3 lines |
| Skills | 4-5 items, 1 line each |
| Most recent role | 3-4 bullets |
| Previous role | 1-2 bullets |
| Older roles | 1 bullet |
| Education | 2-3 entries, 1 line each |
| Languages & Certifications | merged into one section, 1-2 lines |
| Publications / Awards | only if space allows; keep to 1-2 lines, most relevant only |
| References | omit on a 1-pager (or a single "Available upon request." line only if space is left) |

**Keep content first, compress to fit.** For Sergio, the order of levers is: (1) 9pt + geometry scale 0.92 + `\setstretch{0.95}` + `\setlength{\parskip}{0pt}` + `\vspace*{-8pt}` after the title; (2) tighten explicit `\vspace` between entries; (3) only as a genuine last resort, trim the lowest-relevance content per "Relevance-weighted cutting" above. Do not drop below 9pt (readability/ATS) - if it still overflows at 9pt with spacing compressed, then trim a low-relevance line rather than going to 8pt.

## Relevance-weighted cutting (the right way to shrink a CV)

**Cut by signal, not by section.** Static priority lists ("remove oldest education first, then shorten the earliest role...") are wrong when a relevant "lower-priority" item is competing with an irrelevant "higher-priority" item. An older-role bullet that speaks directly to the posting is worth more than a recent-role bullet that does not.

For every candidate line, score three things:

1. **Relevance to THIS posting** — does the line hit a named tool, keyword, or stated responsibility in the job ad?
2. **Uniqueness** — is it the only place this claim appears, or is it duplicated elsewhere in the CV?
3. **Narrative load** — does the cover letter depend on it? If cutting the line would force you to rewrite a cover-letter paragraph, it is load-bearing.

Cut the lowest-total-score line first, regardless of which section it sits in.

### Practical order of cuts (easiest → last resort)

1. **Redundancy.** If an achievement appears in both Core Competencies AND a role bullet, the Core Competencies version is usually the cleaner cut (the experience bullet is more concrete evidence).
2. **Profile-statement fluff.** A sentence that just restates what Publications or Skills will show. ("Peer-reviewed publications on X..." is already a Publications entry — profile can claim it once and stop.)
3. **Low-relevance experience bullets.** A bullet about work that does not touch posting keywords, wherever it sits. This cuts across sections before touching the structural list.
4. **Low-relevance supporting content.** An older-role bullet that does not speak to the target role. A certification that does not touch the posting's stack. A language entry that can be condensed to one line.
5. **Low-relevance publications.** Keep 1-2 publications that best match the posting. Cut the rest before touching experience bullets.
6. **Last-resort structural cuts.** Oldest education entry, tightening an older role to 2 bullets, collapsing Certifications into a single line. These only happen if the relevance-weighted cuts above have already been exhausted.

### Pitfalls to avoid

- Do not mechanically cut from the bottom of a static section list without checking relevance. "Cut the oldest role first" is wrong if that role is literally about the skill the posting asks for.
- Do not cut the one concrete example the cover letter leans on. Relevance is measured against the cover letter you wrote, not just the job posting — interviewers will have read both.
- Do not cut to fit if the fit is borderline (2.02 pages). Prefer `\enlargethispage{2-3\baselineskip}` on a late section for near-misses; reserve content cuts for genuine overflow (content on page 3 that is more than a single trailing section).

## Recommended Section Order

The section order varies by role type:

**For technical / data science / ML roles:**
1. Profile statement / elevator pitch
2. Core competencies / Skills
3. Professional Experience (reverse chronological)
4. Education (reverse chronological)
5. Languages
6. Publications & Awards
7. References

**For domain-specific / specialist roles:**
1. Profile statement / elevator pitch
2. Core competencies / Skills
3. Education (reverse chronological) - credentials are a key qualifier
4. Professional Experience (reverse chronological)
5. Publications & Awards
6. References
