# Simone Bifani

Senior Data Scientist & Team Leader | Machine Learning & Generative AI | PhD in Physics

Professional website: https://bifani.github.io/

## Architecture

The public professional profile is maintained in `profile/*.yaml`. Python validates
the records against `profile/schema.json` and resolves cross-references; Jinja2
generates the LaTeX CV and Hugo Markdown/configuration from the same data.
Anatole remains the Hugo theme.

Edit YAML for factual changes and the templates for formatting or medium-specific
presentation. Do not edit generated Markdown, TeX, TOML or PDFs directly.
Projects use stable IDs and a five-domain taxonomy, not publication dates. The schema's ordered domain enum defines priority; project weights break ties within each employer/domain. Generated Hugo weights reflect that order. Domains are displayed as portfolio subheadings. The
technology stack of each employer is derived from its projects and explicitly
recorded additional technologies.

## Local development (Linux / WSL)

Use uv 0.11, Python 3.11 or 3.12 (3.12 selected by `.python-version`) and Hugo Extended 0.125.5. The CI uses an Ubuntu 24.04 Docker toolchain (see `ci/Dockerfile`).
TeX Live packages are installed from the distribution repositories when the image is built.

```sh
git submodule update --init hugo/themes/anatole
sudo apt-get update
sudo apt-get install -y --no-install-recommends make latexmk texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended texlive-fonts-extra poppler-utils
uv sync --locked
make check
make preview
```

Open http://localhost:1313/. Install Hugo Extended from its official v0.125.5
release if it is not already available.

## Dependency management

`pyproject.toml` declares runtime and development dependencies; `uv.lock` records their complete resolution. CI and Makefile targets use locked environments. To intentionally update dependencies, run `uv lock --upgrade-package PACKAGE`, then `uv sync --locked`, `make check` and review the lockfile diff. Do not edit the lockfile by hand.

## Build targets

| Target | Result |
|---|---|
| `make validate-profile` | Schema and semantic validation |
| `make generate` | Render public LaTeX and Hugo sources |
| `make test` | Automated schema/generation tests |
| `make cv-public` | `cv/build/public/Simone_Bifani_CV.pdf` |
| `make cv-private` | Local-only private CV at `cv/build/private/Simone_Bifani_CV_private.pdf` |
| `make website` | Production site in `hugo/public/` |
| `make preview-build` | Static preview in `preview/`, serve with `python -m http.server 8000 --directory preview` |
| `make preview` | Hugo development server, including public CV |
| `make clean` | Remove generated outputs, preserve local private inputs |

The generator owns the specified root professional Markdown pages, the
`hugo/content/projects/*.md` portfolio section, `hugo/config.toml`, and the two
generated LaTeX entry points. It refuses to overwrite an unmarked existing file
and only removes stale outputs carrying its generated marker. Other hand-authored
sections and the theme submodule are not managed by the generator.

## CV workflow

The approved layout is in `templates/latex/Resume.tex.j2`; professional facts
come from `profile/*.yaml`. The generator creates
`cv/build/generated/Resume.tex`; do not edit generated TeX or PDFs directly.

Run `make cv-public` to create
`cv/build/public/Simone_Bifani_CV.pdf`. This public version omits phone and
email. It is the only CV PDF staged into Hugo and published by CI.

For a private local copy, create the ignored contact file from the example:

```sh
cp cv/personal.example.tex cv/personal.local.tex
# Edit the two contact macros with your details.
make cv-private
```

The private PDF is written to
`cv/build/private/Simone_Bifani_CV_private.pdf`. Public builds never load
`cv/personal.local.tex`, even when it exists. Never commit that file or the
private PDF, or put private values in canonical YAML, GitHub Secrets, issues,
pull requests or logs. Escape TeX-special characters in local contact values.
CI checks both build modes with synthetic contacts only.

To inspect reachable history for private filenames and selected credential
signatures, run `uv run --locked python -m scripts.qa_privacy --history` in a
full clone. This heuristic check does not cover deleted remote refs, external
caches, forks or previously downloaded copies.

## Privacy and publication

The repository is public. Do not commit contact details, private CVs, local TeX
files, signatures or confidential customer data. Private compilation requires an
explicit target and an ignored local file; public compilation never reads it.

CI validates pull requests, builds the public PDF and website, and uploads
`website-preview` and `curriculum-vitae` artifacts. To review a proposed CV, open
 the PR's successful GitHub Actions run and download the separate
 `curriculum-vitae` artifact (ZIP containing only the public PDF). Artifacts
 are retained for 14 days. Only main can deploy to
`gh-pages`. The public PDF is generated during the build rather than committed
to the source branch.

The photography gallery is maintained separately at
https://github.com/bifani/photogallery.

## Quality checks

Run `make check` for lockfile verification, schema validation, tests and Ruff lint. Install local Git hooks with `uv run --locked prek install --overwrite`; run `uv run --locked prek run --all-files` to check them manually. The repository uses native `prek.toml` hook configuration. Validate it with `uv run --locked prek validate-config prek.toml`. Install Chromium with `uv run --locked python -m playwright install chromium` before running browser QA. CI also checks published PDF content and annotations, internal resources and responsive browser rendering. External credential validation is manual; a reachable page alone is not proof of certificate ownership.

## Browser and security audits

The pull request build runs responsive Chromium checks. Install Chromium with
`uv run --locked python -m playwright install chromium`, then run
`make test-browser`.

For a visual capture, first run `make preview-build`, then:

```sh
uv run --locked python -m scripts.qa_visual
uv run --locked python -m scripts.qa_visual_compare qa/visual-baseline.json visual-reports/manifest.json --strict
```

The security audit in `.github/workflows/audit.yml` runs on pull requests that
change workflow, CI toolchain or dependency files. It audits locked
dependencies, GitHub Actions workflows and the CI container image. No manually
dispatched extended-browser workflow is currently defined.

## Change workflow

Create a dedicated branch and pull request for each focused intervention. Review
changes and require successful CI against the current main baseline before
merging. Verify deployment after each merge and delete merged branches.

## CI build caches

The toolchain image is tagged by the hash of `ci/Dockerfile` and reused from
GHCR on subsequent runs. Trusted main runs build and publish missing images;
PRs pull the image if accessible, otherwise build locally without publishing.
The first build is intentionally cold. GHCR package permissions/visibility may
need configuration if the package is not accessible to the workflow.
The uv cache and Chromium cache are keyed by toolchain identity and lockfile.
The public PDF cache uses the generated LaTeX source, Makefile, lockfile and
actual toolchain image identity. Only main saves the PDF after privacy and
regression checks. Cached PDFs are validated again before deployment; private
compilation uses synthetic contacts and is never cached. Local Make targets
retain their default fresh compilation behaviour; CI alone passes CV_PREBUILT=1
for the already compiled/restored PDF. Review GitHub Actions step durations
across cold and warm runs to measure the actual improvement.

## ShinyStat

The original ShinyStat counter is rendered once in the sidebar footer on the
production site only. Before enabling analytics, ensure optional profiling
features are disabled in the ShinyStat account and that the configuration meets
applicable privacy requirements. The account ID and enable switch are maintained
in profile/personal.yaml. The website links to the provider privacy notice and
opt-out page. If profiling is enabled, disable this integration until a suitable
consent mechanism is in place.
