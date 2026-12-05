# Curriculum vitae

The approved v7 design is retained in `templates/latex/Resume.tex.j2`.
Professional facts are maintained in `profile/*.yaml`. The generator creates
`cv/build/generated/Resume.tex`; do not edit it directly.

## Public CV

From the repository root:

```sh
make cv-public
```

Output: `cv/build/public/Simone_Bifani_CV.pdf`. This is the only PDF staged
into Hugo and published by CI. It omits telephone and email.

## Private CV (local only)

```sh
cp cv/personal.example.tex cv/personal.local.tex
# Edit the two contact macros in personal.local.tex with your details.
make cv-private
```

Output: `cv/build/private/Simone_Bifani_CV_private.pdf`.
The private wrapper enables the private contact definitions explicitly.
Public builds do not load this file, even if it is present.

Never commit the local contact file or private output. Both are ignored by Git.
Do not place private values in canonical YAML, GitHub Secrets, issues, pull
requests or logs. Keep a separate secure backup if needed. If a local file
contains TeX-special characters, escape them appropriately.

Run `make test` after changing data or templates. See the root README for
dependencies. CI checks public/private compilation with synthetic contacts only.
