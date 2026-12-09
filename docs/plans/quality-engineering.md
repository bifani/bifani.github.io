# Lean CI/CD and repository simplification

Approved 2026-12-08. Supersedes the previous enterprise-style roadmap. Preserve design, public/private boundaries, original media, existing deployment semantics and reproducible builds. Work through PRs; merge only after relevant checks pass.

## Essential checks
- Both: locked dependencies, lint and unit tests, build, internal links/resources, public artifact validation, representative browser smoke, deployment verification.
- Portfolio: canonical YAML/schema, public/private separation, public three-page CV and downloadable preview.
- Gallery: original media integrity, incremental cache correctness, public staging and lightbox/download UI behavior.

## Verified status (2026-12-09)

- `main` is `258f25bb6c518b928379693c7455ef009043b2c0` and matches `origin/main`.
- The latest `main` publishing run, [#48038643661](https://github.com/bifani/bifani.github.io/actions/runs/48038643661), passed and deployed. The website and public CV returned HTTP 200.
- The last measured simplified PR build took 145 seconds; the latest deployment build and deploy took about 184 seconds. These are observations, not performance gates.
- Dependency and container security scans are consolidated in the scheduled/manual audit. Responsive Chromium checks remain in the ordinary build; extended PDF, accessibility, visual and cross-browser checks are opt-in.
- The workflow inventory still has separate PR, deployment, security-audit, extended-browser, workflow-lint and reusable-build files. Their triggers are distinct; consolidating audit and workflow-lint entry points has not yet been justified against added conditional logic.
- The visual comparison was restricted to pull requests even though no extended-build caller runs on a PR. Extended audit builds now compare against the checked-out reviewed baseline; a future extended PR uses the base-branch manifest.
- The profile workflow, generator, tests, lockfile, README and Makefile were inventoried. `make check` passed locally: profile validation, 52 tests and Ruff. Full site/PDF/browser builds were not run locally.

## Simplification
- [x] Inventory workflows, scripts, tests, dependencies and build targets; record measured run times.
- [x] Consolidate expensive security scans into a scheduled/manual audit; retain Dependabot and workflow lint.
- [x] Keep extended browser, visual, accessibility and PDF QA out of ordinary PR builds while preserving responsive Chromium smoke tests.
- [x] Restore visual-manifest comparison for extended audit executions and select the appropriate baseline for audit versus PR runs.
- [ ] Reduce workflow entry points toward CI, deployment and audit without coupling unrelated schedules or adding conditional orchestration.
- [ ] Simplify build triggers, caches, artifacts and repeated setup only where measurements demonstrate redundant work; preserve the exact validated deployment artifact and public/private CV boundary.
- [ ] Remove unused scripts or dependencies only after repository-wide reference checks; simplify documentation where it is materially redundant.
- [ ] Run extended audit and verify its baseline comparison; verify CI and deployment for the proposed change.

## Outstanding

- Pull request #60 was merged with green checks; the latest post-merge deployment succeeded.
- No open portfolio PRs were present at verification.
- Re-run the extended browser workflow to verify the now-reachable visual comparison. Confirm any further workflow, cache or dependency reductions with measured benefit before changing them.
- Do not merge implementation PRs until their checks pass and the owner explicitly authorizes the merge.

Target: ordinary PR around two minutes, warm deployment around three minutes where feasible; full gallery rebuild excluded. No new shared repository, complex severity policy, PDF/UA program, performance budgets or periodic monitoring infrastructure. SHA pinning remains a maintenance practice, not a separate expansion project.

## Historical evidence
Previous roadmap retained in Git history (blob 36828093a217d385b42860fdbdfac8a9887ee8d1). Do not resume its backlog automatically.
