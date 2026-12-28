> **Archived status snapshot:** This plan records checks verified on 2026-12-09. Its workflow inventory and outstanding items have not been revalidated against the current `main`; treat them as historical evidence, not confirmed current status.

# Lean CI/CD and repository simplification

Approved 2026-12-08. Supersedes the previous enterprise-style roadmap. Preserve design, public/private boundaries, original media, existing deployment semantics and reproducible builds. Work through PRs; merge only after relevant checks pass.

## Essential checks
- Both: locked dependencies, lint and unit tests, build, internal links/resources, public artifact validation, representative browser smoke, deployment verification.
- Portfolio: canonical YAML/schema, public/private separation, public three-page CV and downloadable preview.
- Gallery: original media integrity, incremental cache correctness, public staging and lightbox/download UI behavior.

## Verified status (2026-12-09)

- `main` is `c2a08fb25f55fa8ab02142488fc6dc402ea13485`. PR [#61](https://github.com/bifani/bifani.github.io/pull/61) merged after its build and workflow-lint checks passed.
- The post-merge [publish run #48291834598](https://github.com/bifani/bifani.github.io/actions/runs/48291834598) passed: 160 seconds for the build and 9 seconds for deployment. The site and public CV returned HTTP 200.
- The updated PR build [#48291218180](https://github.com/bifani/bifani.github.io/actions/runs/48291218180) passed in 168 seconds. The manual [extended audit #48292044964](https://github.com/bifani/bifani.github.io/actions/runs/48292044964) passed in 341 seconds, including the visual-manifest comparison against the checked-out baseline.
- Earlier measured builds took 145 seconds for a simplified PR and about 184 seconds for build plus deployment. The measurements vary by run and do not establish a performance improvement.
- Dependency and container security scans are consolidated in the scheduled/manual audit. Responsive Chromium checks remain in the ordinary build; extended PDF, accessibility, visual and cross-browser checks are opt-in.
- The workflow inventory still has separate PR, deployment, security-audit, extended-browser, workflow-lint and reusable-build files. Their triggers are distinct; consolidating audit and workflow-lint entry points has not yet been justified against added conditional logic.
- The profile generator, tests, lockfile, README, Makefile, scripts and direct dependencies were inventoried. No unused script or dependency was identified for safe removal. Local `make check` passed: profile validation, 52 tests and Ruff. The complete website/PDF build and extended audit were verified in GitHub Actions, not locally.

## Simplification
- [x] Inventory workflows, scripts, tests, dependencies and build targets; record measured run times.
- [x] Consolidate expensive security scans into a scheduled/manual audit; retain Dependabot and workflow lint.
- [x] Keep extended browser, visual, accessibility and PDF QA out of ordinary PR builds while preserving responsive Chromium smoke tests.
- [x] Restore visual-manifest comparison for extended audit executions and select the appropriate baseline for audit versus PR runs; the manual audit passed.
- [x] Check references to scripts and direct dependencies; no safe removals were found.
- [ ] Reduce workflow entry points toward CI, deployment and audit without coupling unrelated schedules or adding conditional orchestration.
- [ ] Simplify build triggers, caches, artifacts and repeated setup only where measurements demonstrate redundant work; preserve the exact validated deployment artifact and public/private CV boundary.
- [x] Document local builds and manual audit execution; keep the portfolio’s existing build instructions where still relevant.
- [x] Verify PR CI, post-merge deployment, live site and public CV.

## Outstanding

- No open portfolio PRs remained after #61 merged.
- Workflow-entrypoint consolidation and further cache/artifact reduction remain open; make those changes only when they remove measured redundant work without adding conditional orchestration.
- Do not merge implementation PRs until their checks pass and the owner explicitly authorizes the merge.

Target: ordinary PR around two minutes, warm deployment around three minutes where feasible; full gallery rebuild excluded. No new shared repository, complex severity policy, PDF/UA program, performance budgets or periodic monitoring infrastructure. SHA pinning remains a maintenance practice, not a separate expansion project.

## Historical evidence
Previous roadmap retained in Git history (blob 36828093a217d385b42860fdbdfac8a9887ee8d1). Do not resume its backlog automatically.
