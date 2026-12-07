UV ?= uv
PYTHON ?= $(UV) run --locked python
HUGO ?= hugo
LATEXMK ?= latexmk
PDF_NAME := Simone_Bifani_CV.pdf
PUBLIC_PDF := cv/build/public/$(PDF_NAME)
PRIVATE_PDF := cv/build/private/Simone_Bifani_CV_private.pdf
SITE_PDF := hugo/static/documents/$(PDF_NAME)
LATEX_FLAGS := -pdf -interaction=nonstopmode -halt-on-error -file-line-error -pdflatex='pdflatex -no-shell-escape %O %S'

.PHONY: validate-profile generate test cv-public cv-private stage-public-cv website preview preview-build clean

validate-profile:
	$(PYTHON) -m scripts.validate_profile

generate:
	$(PYTHON) -m scripts.generate

test:
	$(PYTHON) -m pytest -q

cv-public: generate
	mkdir -p cv/build/public
	cd cv && $(LATEXMK) $(LATEX_FLAGS) -outdir=build/public -jobname=Simone_Bifani_CV build/generated/Resume.tex
	test -s $(PUBLIC_PDF)

cv-private: generate
	@test -f cv/personal.local.tex || (echo "Copy cv/personal.example.tex to cv/personal.local.tex and fill in your local contact details." >&2; exit 1)
	mkdir -p cv/build/private
	cd cv && $(LATEXMK) $(LATEX_FLAGS) -outdir=build/private -jobname=Simone_Bifani_CV_private build/generated/PrivateResume.tex
	test -s $(PRIVATE_PDF)

stage-public-cv: $(if $(filter 1,$(CV_PREBUILT)),generate,cv-public)
	test -s $(PUBLIC_PDF)
	mkdir -p hugo/static/documents
	cp $(PUBLIC_PDF) $(SITE_PDF)

website: stage-public-cv
	cd hugo && $(HUGO) --cleanDestinationDir
	$(PYTHON) -m scripts.validate_build hugo/public

preview-build: stage-public-cv
	cd hugo && $(HUGO) --baseURL http://localhost:8000/ --destination ../preview --cleanDestinationDir
	$(PYTHON) -m scripts.validate_build preview

preview: stage-public-cv
	cd hugo && $(HUGO) server

clean:
	$(PYTHON) -m scripts.generate --clean
	rm -rf cv/build hugo/public hugo/resources/_gen preview
	rm -f $(SITE_PDF)

.PHONY: check lint sync lock-check
sync:
	$(UV) sync --locked

lock-check:
	$(UV) lock --check

check: lock-check validate-profile test lint

lint:
	$(PYTHON) -m ruff check scripts tests

.PHONY: test-browser validate-public test-credentials

test-browser:
	$(PYTHON) -m scripts.qa_browser

validate-public:
	$(PYTHON) -m scripts.qa_public hugo/public --base-url https://bifani.github.io/
	@if test -d preview; then $(PYTHON) -m scripts.qa_public preview --base-url http://localhost:8000/; fi

test-credentials:
	$(PYTHON) -m scripts.qa_credentials
