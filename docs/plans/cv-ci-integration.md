# CV and website integration — implementation plan

## Scope and baseline

Base branch: `feature/professional-website-refresh` at `38de64f04c235a107765bee7618500c7a77ab7b1`. Source CV: approved LaTeX v7 (inspect the actual archive before importing). Keep Hugo Extended 0.125.5, the pinned Anatole theme, the current website content and separate Photo Gallery. Keep the repository public. No numeric highlights panel.

## Target structure

```text
cv/
  Resume.tex
  personal.example.tex
  personal.local.tex       # local only, ignored
  README.md
  build/                   # ignored
Makefile
hugo/
  static/documents/        # generated public PDF, ignored
.github/workflows/actions.yml
docs/plans/cv-ci-integration.md
```

## Phase 1 — Import and privacy boundary

- Inspect v7 Resume.tex, packages, assets, metadata and dependencies. Import only the files needed to compile the CV; do not import signatures, private documents, Cover Letter, Europass or the full original archive.
- Remove private phone and other non-public contact data from tracked sources, comments and metadata before the first commit. Public contact: city, professional links; email only if approved for public use (omit pending confirmation).
- Provide an empty example of the optional local contact definitions.
- Add an explicit private build flag: the default/public mode never reads personal.local.tex, even when present. Private mode loads it only when explicitly selected; fail clearly if missing.
- Ignore local contact files, build directories, LaTeX intermediates and generated CV PDFs before adding sources. Never put personal data in GitHub Secrets for this workflow.
- Preserve the v7 layout, technology stacks, British English and content; no unrelated editorial changes.

## Phase 2 — Local build

- Add make cv-public and make cv-private, with separate output directories and names. Compile using latexmk with pdfLaTeX, halt on errors and noninteractive mode.
- Add make website and make preview (public mode only); the private PDF must never be copied into Hugo.
- Document Linux/WSL prerequisites and commands. Pin or document TeX distribution and package versions; verify the exact package list from the source.
- Validate public/private mode with synthetic test contacts, never real private values in CI.

## Phase 3 — CI and publication

- Extend existing workflow to validate pull requests targeting both master and the parent feature branch; keep deployment restricted to master, not the stacked PR.
- Use least privilege: read-only build job; write permission only for the existing gh-pages deployment job. No secrets for public CV compilation.
- Compile public CV before both Hugo builds; copy only the verified public PDF to hugo/static/documents/Simone_Bifani_CV.pdf.
- Validate PDF existence, page count, text extraction and absence of synthetic private contacts; check public source for accidental local-contact file tracking.
- Validate generated PDF and links in production and localhost preview output.
- Upload website-preview and curriculum-vitae artifacts (public PDF only), with 14-day retention; fail on missing output.
- Keep existing deployment mechanism and Photo Gallery URL unchanged. Do not commit generated PDF to the source branch.

## Phase 4 — Website integration

- Add a CV page and homepage download link to /documents/Simone_Bifani_CV.pdf.
- Add a compact CV navigation item without reintroducing horizontal overflow. Preserve theme switcher and mobile navigation.
- Verify download from localhost preview and both light/dark layouts. No private CV link.

## Phase 5 — Documentation and review

- Update root README and add cv/README.md with local/private workflow, publication boundary, dependency setup and troubleshooting.
- Document coordinated updates to Hugo Markdown and LaTeX in contribution instructions (including Copilot instructions if appropriate).
- Use atomic commits: privacy-safe import, local build tooling, CI, website links, docs/tests.
- Open a stacked PR targeting feature/professional-website-refresh. After the parent PR merges, retarget to master and revalidate; do not deploy without approval.

## Acceptance criteria

- Public CV builds from a clean checkout without private inputs, and remains free of private fields even with a synthetic local file present.
- Private CV builds locally only, includes explicitly supplied local contact fields, and is ignored by Git.
- No personal.local.tex, private PDF, private values or unrelated personal documents in tracked files, CI logs, artifacts or deployed output.
- Public PDF retains approved v7 layout and substantive content; inspect rendered pages and extracted text.
- Both website builds contain the PDF and working download links; artifact is usable with python -m http.server 8000.
- Stacked PR build succeeds; no deployment from any feature branch; master and Photo Gallery remain unchanged until approved merge.

## Follow-up (not in scope)

Single source of truth using structured YAML and Jinja2 templates for shared profile fields, with separate editorial text for PDF and web. For this phase, shared Git versioning and coordinated edits do not automatically guarantee content parity. Consider an explicit consistency checker before migrating templates.

## Decisions pending implementation

Confirm public email policy; default to omission. Inspect actual v7 source and choose a reproducible TeX environment after package discovery. Review visual navigation fit and public PDF before publishing. No change to repository visibility or GitHub plan.
