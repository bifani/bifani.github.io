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
Projects use stable IDs and explicit weights, not publication dates. The
technology stack of each employer is derived from its projects and explicitly
recorded additional technologies.

## Local development (Linux / WSL)

Use Python 3.11 or 3.12 and Hugo Extended 0.125.5. The CI runs on Ubuntu 24.04;
TeX Live packages are installed from the distribution repositories.

```sh
git submodule update --init hugo/themes/anatole
sudo apt-get update
sudo apt-get install -y --no-install-recommends make latexmk texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended texlive-fonts-extra poppler-utils
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make validate-profile
make test
make preview
```

Open http://localhost:1313/. Install Hugo Extended from its official v0.125.5
release if it is not already available.

## Build targets

| Target | Result |
|---|---|
| `make validate-profile` | Schema and semantic validation |
| `make generate` | Render public LaTeX and Hugo sources |
| `make test` | Automated schema/generation tests |
| `make cv-public` | `cv/build/public/Simone_Bifani_CV.pdf` |
| `make cv-private` | Local-only private CV (see [cv/README.md](cv/README.md)) |
| `make website` | Production site in `hugo/public/` |
| `make preview-build` | Static preview in `preview/`, serve with `python -m http.server 8000 --directory preview` |
| `make preview` | Hugo development server, including public CV |
| `make clean` | Remove generated outputs, preserve local private inputs |

The generator owns the specified root professional Markdown pages, the
`hugo/content/projects/*.md` portfolio section, `hugo/config.toml`, and the two
generated LaTeX entry points. It refuses to overwrite an unmarked existing file
and only removes stale outputs carrying its generated marker. Other hand-authored
sections and the theme submodule are not managed by the generator.

## Privacy and publication

The repository is public. Do not commit contact details, private CVs, local TeX
files, signatures or confidential customer data. Private compilation requires an
explicit target and an ignored local file; public compilation never reads it.

CI validates pull requests, builds the public PDF and website, and uploads
`website-preview` and `curriculum-vitae` artifacts. Only master can deploy to
`gh-pages`. The public PDF is generated during the build rather than committed
to the source branch.

The photography gallery is maintained separately at
https://github.com/bifani/photogallery.

## Quality checks

Run `make check` for schema validation, tests and Ruff lint. Install pre-commit separately and run `pre-commit install` with the project virtual environment active. CI also checks published PDF content and annotations, internal resources and responsive browser rendering. External credential validation is manual; a reachable page alone is not proof of certificate ownership.
