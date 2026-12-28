> **Archived plan:** This is the original CV and website integration plan, retained for historical context. Its phases, pending decisions and acceptance checklist describe the migration at that time; they are not a current backlog. For the later CI status snapshot, see [quality-engineering status snapshot](quality-engineering-2026-12-09.md).

# CV and website integration — implementation plan

## Scope and baseline

Base branch: `feature/professional-website-refresh` at `38de64f04c235a107765bee7618500c7a77ab7b1`. Source CV: approved LaTeX v7 (inspect the actual archive before importing). Keep Hugo Extended 0.125.5, the pinned Anatole theme, the current website content and separate Photo Gallery. Keep the repository public. No numeric highlights panel.

## Content architecture — single source of truth (in scope)

Use structured public YAML as the canonical source for all shared professional content, Python for loading/validation and Jinja2 for rendering both LaTeX and Hugo Markdown. Keep Anatole and Hugo's native HTML templates unchanged. Shared facts (names, dates, roles, project associations, technologies, counts, qualifications, credentials and links) must be declared once. Allow medium-specific summaries and descriptions in the same canonical records so the web can remain richer than the PDF without duplicating factual fields. Do not copy confidential client names or private contacts into public YAML.

## Target structure

```text
profile/
  personal.yaml            # public identity and professional links
  experience.yaml          # employer and role records
  projects.yaml            # anonymised portfolio, stable IDs
  skills.yaml              # canonical technology catalogue
  education.yaml
  certifications.yaml
  research.yaml
  languages.yaml
  schema.json              # validation contract
scripts/
  generate.py
  validate_profile.py
templates/
  latex/Resume.tex.j2
  hugo/                    # Markdown/front matter templates
tests/
  fixtures/                # synthetic contacts only
  test_profile.py
  test_generation.py
pyproject.toml
uv.lock                    # locked dependencies
cv/
  personal.example.tex
  personal.local.tex       # local only, ignored
  README.md
  build/                   # generated LaTeX and PDF, ignored
Makefile
hugo/
  content/                 # managed generated professional pages + unmanaged content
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

## Phase 2 — Canonical data and Jinja2 generation

- Inventory and reconcile the actual v7 CV against the parent branch's Markdown and config. Record discrepancies explicitly; use confirmed corrections, preserve genuinely distinct web/CV narratives, and do not silently invent dates, credentials or technology associations.
- Migrate public personal details, summary, employers, roles, research appointments, projects, skills, education, certifications, publications, awards and languages into versioned YAML. Assign stable IDs; use employer/role and skill references from projects and experience, and keep portfolio selection and order explicit rather than using publication dates.
- Store shared numerical facts such as direct reports and publication count once; reference them in both output formats. Maintain separate fields such as cv_summary/web_summary and cv_bullets/web_description only for medium-specific editorial choices. Keep all private data outside the YAML and generated web files.
- Validate YAML with safe loading and a strict JSON Schema (required fields, types, enums, unknown fields rejected). Add semantic checks for unique IDs, valid cross-references, date ranges/current status, duplicate technology names, public URLs and public-field allowlists. Pin Python dependencies (Jinja2, PyYAML, jsonschema, pytest) and document the supported Python version.
- Build a deterministic Python CLI to render CV and web targets from the same validated profile, using Jinja2 StrictUndefined. Use custom LaTeX delimiters and explicit escaping filters for TeX special characters, Unicode and URLs; serialize Markdown front matter safely rather than interpolating arbitrary YAML. Keep generated LaTeX and Markdown separate from templates. Preserve the existing CV design and website URLs, project grouping, links and responsive fixes.
- Treat generated output as disposable: ignore generated LaTeX/PDF and specifically managed Hugo paths, migrate tracked generated pages out of Git in the same commit, and preserve hand-authored pages and Photo Gallery. Document a managed-output manifest; generation may replace only explicitly owned paths and must never delete unrelated content. Generate homepage, About, Experience, Projects, Technical Skills, Research, Qualifications, CV download page and shared site metadata where applicable; keep Hugo config/theme settings authored separately (generated public metadata overlay if needed).
- Use output-independent public data generation; private contact insertion remains an explicit local-only LaTeX compilation step, not a Jinja input to public/web generation.
- Add tests for schema and references, deterministic generation, escaping, absence of private data, and representative shared facts in both outputs. Validate generated links and assert no stale or duplicate managed pages.

## Phase 3 — Local build

- Add make validate-profile and make generate; all builds depend on validation and deterministic generation. Add make cv-public and make cv-private, with separate output directories and names. Compile using latexmk with pdfLaTeX, halt on errors and noninteractive mode.
- Add make website and make preview (public mode only); the private PDF must never be copied into Hugo.
- Document Linux/WSL prerequisites and commands. Pin or document TeX distribution and package versions; verify the exact package list from the source.
- Validate public/private mode with synthetic test contacts, never real private values in CI.

## Phase 4 — CI and publication

- Extend existing workflow to validate pull requests targeting both master and the parent feature branch; keep deployment restricted to master, not the stacked PR.
- Use least privilege: read-only build job; write permission only for the existing gh-pages deployment job. No secrets for public CV compilation.
- Install pinned Python dependencies, validate canonical YAML, run tests and render both targets before compilation. Compile public CV before both Hugo builds; copy only the verified public PDF to hugo/static/documents/Simone_Bifani_CV.pdf.
- Validate PDF existence, page count, text extraction and absence of synthetic private contacts; check public source for accidental local-contact file tracking.
- Validate generated PDF and links in production and localhost preview output.
- Upload website-preview and curriculum-vitae artifacts (public PDF only), with 14-day retention; fail on missing output.
- Keep existing deployment mechanism and Photo Gallery URL unchanged. Do not commit generated PDF to the source branch.

## Phase 5 — Website integration

- Add a CV page and homepage download link to /documents/Simone_Bifani_CV.pdf.
- Add a compact CV navigation item without reintroducing horizontal overflow. Preserve theme switcher and mobile navigation.
- Verify download from localhost preview and both light/dark layouts. No private CV link.

## Phase 6 — Documentation and review

- Update root README and add cv/README.md with local/private workflow, publication boundary, dependency setup and troubleshooting.
- Document the canonical YAML editing workflow, medium-specific fields, schema evolution, generator ownership, and reproducible builds in README and Copilot instructions. Do not edit generated Markdown or LaTeX directly.
- Use atomic commits: privacy-safe import, canonical data/schema, Jinja generators/templates, migration of generated pages, local build tooling, CI, website links, docs/tests.
- Open a stacked PR targeting feature/professional-website-refresh. After the parent PR merges, retarget to master and revalidate; do not deploy without approval.

## Acceptance criteria

- One validated canonical profile supplies shared facts to both the CV and website; changing a shared field once updates both outputs on regeneration without manual edits.
- Clean checkout generation and repeated builds produce identical source outputs from the same inputs; tests reject invalid references, missing template variables and malformed records.
- Generated files are not tracked as independent editable sources; hand-authored content and existing URLs remain intact.
- Both formats preserve appropriate editorial detail, confirmed facts and the existing design. No invented project dates, private client names or unrelated changes.

- Public CV builds from a clean checkout without private inputs, and remains free of private fields even with a synthetic local file present.
- Private CV builds locally only, includes explicitly supplied local contact fields, and is ignored by Git.
- No personal.local.tex, private PDF, private values or unrelated personal documents in tracked files, CI logs, artifacts or deployed output.
- Public PDF retains approved v7 layout and substantive content; inspect rendered pages and extracted text.
- Both website builds contain the PDF and working download links; artifact is usable with python -m http.server 8000.
- Stacked PR build succeeds; no deployment from any feature branch; master and Photo Gallery remain unchanged until approved merge.

## Decisions pending implementation

Confirm public email policy; default to omission. Inspect actual v7 source and choose a reproducible TeX environment after package discovery. Review visual navigation fit and public PDF before publishing. No change to repository visibility or GitHub plan.

## QA and hardening (2026-12-05)

- Initial CI run 47561046639 passed: 18 tests; public/private CVs three pages; preview and public PDF uploaded; deployment skipped.
- Reviewed approved v7 skills and removed three extra standalone items; GitLab retained as explicitly confirmed. See qa/skills-review.md.
- Added PDF content/annotation, metadata/privacy, internal-resource and responsive browser regression checks. New CI results pending verification.
- Removed references to nonexistent PNG favicons by overriding the pinned theme head partial; retain existing ICO.
- Updated official Actions to Node 24 compatible majors; deployment action unchanged. Added Ruff config, local pre-commit hooks, Dependabot and EditorConfig.
- Remaining: verify new CI, browser theme toggle/mobile navigation specifically, external certificate reachability, exact content parity, uv lock generation and visual review before merge. No deployment authorised.

## Final environment audit

Run 47573418568 passed: uv resolved 28 packages; 19 pytest tests, Ruff, both PDF modes, internal references, responsive and interaction checks passed. Five credential URLs returned HTTP 200; FutureLearn returned HTTP 403 (inconclusive). Lockfile recovered directly from the runner's base64 log and committed; remove migration-only bootstrap and obsolete requirements files. Final clean locked build pending. No deployment authorised for PR #2.
