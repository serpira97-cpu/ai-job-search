---
inclusion: always
---

# Tech & toolchain

External tools the agents shell out to. All must be on `PATH` before running Kiro.

- **bun** (`~/.bun/bin`) — runs the TypeScript portal-search CLIs under
  `.agents/skills/*/cli/`. Example:
  `bun run .agents/skills/linkedin-search/cli/src/cli.ts search -q "<kw>" -l "Spain" --jobage 30 --format table`
  then `... detail <jobID> --format plain`. Always read the posting text to
  confirm remote/hybrid — the LinkedIn location tag is unreliable.
- **TinyTeX** (on this Windows laptop: `C:\Users\pisergi\AppData\Roaming\TinyTeX\bin\windows`, already on PATH) — compile documents:
  - CV: `lualatex cv/main_<Company>_<Role>.tex`  (font: TeX Gyre Termes, all black)
  - Cover letter: `xelatex cover_letters/cover_<Company>_<Role>.tex`
  - Required packages: `tex-gyre`, `setspace`, `fontawesome5`, `fontawesome6`,
    `moderncv` (`tlmgr install ...`).
- **python3** + `pypdf`, `openpyxl` — `tools/verify_pdf.py` (ATS text-layer check),
  `salary_lookup.py`, tracker I/O.

Hard rules (see #[[file:CLAUDE.md]] for the full checklist):
- Documents in **English**, **1 page**, impact-first bullets; compress
  typographically to fit, do not drop content.
- Always compile the PDF and verify page count + ATS text extraction before
  presenting. "Looks fine in the .tex" is not acceptable.
- Never fabricate skills/experience; leave genuine gaps visible, never keyword-stuff.
