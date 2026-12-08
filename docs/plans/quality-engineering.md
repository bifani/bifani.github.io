# Lean CI/CD and repository simplification

Approved 2026-12-08. Supersedes the previous enterprise-style roadmap. Preserve design, public/private boundaries, original media, existing deployment semantics and reproducible builds. Work through PRs; merge only after relevant checks pass.

## Essential checks
- Both: locked dependencies, lint and unit tests, build, internal links/resources, public artifact validation, representative browser smoke, deployment verification.
- Portfolio: canonical YAML/schema, public/private separation, public three-page CV and downloadable preview.
- Gallery: original media integrity, incremental cache correctness, public staging and lightbox/download UI behavior.

## Simplification
- [ ] Inventory workflows, scripts, tests and dependencies; measure current run durations.
- [ ] Move expensive security scans off ordinary PRs; consolidate into a monthly/manual audit. Keep Dependabot and workflow lint on workflow changes.
- [ ] Move extended browser, visual, accessibility and Lighthouse checks to manual audit; retain essential smoke tests.
- [ ] Simplify build triggers, caching, artifacts and redundant validation; preserve exact validated deployment artifact.
- [ ] Remove unused scripts/configuration only after checking references; simplify Makefile and documentation.
- [ ] Verify green CI and live deployments; compare timings and document limitations.

Target: ordinary PR around two minutes, warm deployment around three minutes where feasible; full gallery rebuild excluded. No new shared repository, complex severity policy, PDF/UA program, performance budgets or periodic monitoring infrastructure. SHA pinning remains a maintenance practice, not a separate expansion project.

## Historical evidence
Previous roadmap retained in Git history (blob 36828093a217d385b42860fdbdfac8a9887ee8d1). Do not resume its backlog automatically.
