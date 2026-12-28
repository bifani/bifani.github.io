# Repository instructions

- Use `profile/*.yaml` as the single authoritative source for public profile
  facts. Keep stable IDs, valid role/employer/technology references and explicit
  project ordering. Do not invent dates, outcomes or customer names.
- Preserve CV/web editorial differences in the canonical records. Reference
  shared numerical facts via the existing fact tokens; derive employer
  technology stacks from project technologies and explicit supplemental skills.
- Use Jinja2 templates for content rendering and Anatole for Hugo layout.
  Never manually edit generated TeX, Markdown, TOML or PDF files.
- Keep the approved CV design, no numerical highlights panel, employer-neutral
  homepage, responsive navigation and separate Photo Gallery link.
- The repository is public: never add private contact details, private CVs,
  confidential project data or credentials to tracked files or CI artifacts.
  Only `make cv-private` can load `cv/personal.local.tex`.
- Run `make validate-profile`, `make test`, `make cv-public` and
  `make website` after relevant changes. Use `make preview-build` to validate
  preview output. Document blockers instead of claiming unrun tests passed.
- Use a dedicated branch and pull request for each focused intervention. Review
  the diff, require successful CI on the current master baseline, then merge.
  Never push routine changes directly to master. Verify deployment and branch
  cleanup after merge. Keep the public CV as a separate PR artifact; never
  upload the private CV.
- Use focused atomic commits. Keep current implementation plans under `plans/`
  and QA evidence under `qa/`. Label archived plans and date status snapshots;
  update actionable status only after verifying the current main branch.
