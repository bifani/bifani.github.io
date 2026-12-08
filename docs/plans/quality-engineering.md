# Quality engineering and CI/CD roadmap

Approved scope: professional portfolio and CV only. Preserve current design, three-page CV, canonical YAML, public/private separation and crawler policy. No changes to the photography repository. Dedicated PRs, no direct master edits, full CI on current master baseline before merging, successful deployment before the next merge. Record PRs, run IDs and outcomes in this plan or linked PR descriptions. Do not waive gates to accelerate progress.

## Baseline (2026-12-07)

Master: `ac35027369a5c0eee0b2367fb3e9298e7ad84cff`. No open PRs at baseline. Successful master run [47644082682](https://github.com/bifani/bifani.github.io/actions/runs/47644082682); last feature PR run [47643719299](https://github.com/bifani/bifani.github.io/actions/runs/47643719299) successful.

| Metric | PR #17 | Master |
|---|---:|---:|
| Build job wall time (s) | 115 | 107 |
| Toolchain preparation (s) | 26 | 71 |
| Canonical validation (s) | 5 | 9 |
| Browser tests (s) | 55 | not run |
| Deploy job (s) | not run | 18 |

These are observed job/step durations, not controlled cold/warm measurements. Record cache-hit evidence and repeat comparable runs before drawing performance conclusions. Do not treat skipped steps as passing tests.

Existing coverage: schema and reference validation, deterministic generation, pytest/Ruff/prek, privacy/history checks, synthetic private/public CV builds, three-page PDF and metadata/URL verification, internal resources, responsive Chromium tests (five widths, two themes, six pages), credential reachability (non-blocking). Artifacts: curriculum-vitae and website-preview (14 days), pages-site (1 day). Build and deploy currently share actions.yml.

## Incremental backlog

- [ ] 01 Baseline and roadmap: establish inventory, record current timings, establish acceptance and later controlled cache measurements.
- [ ] 02–03 CI/CD refactor: shared build workflow called by PR CI and master deploy; remove stale branch trigger; least privilege; retain stable required checks or coordinate their migration; avoid duplicate validation while retaining prek configuration coverage; upload public artifacts after privacy checks, before browser tests; no duplicate compilation; preserve deployment gates. Keep Makefile commands usable locally.
- [ ] 04–06 Technical SEO: audit generated HTML, unique titles/descriptions, canonical, sitemap, robots, Open Graph/Twitter, Person/ProfilePage JSON-LD from public facts; enforce structural regressions without changing crawler policy.
- [ ] 07–09 Accessibility: pinned axe-core, all content pages, representative desktop/mobile and light/dark; baseline, remediate findings, enforce regression checks; keyboard, focus, landmarks and semantics. Automated checks do not certify WCAG 2.2 AA.
- [ ] 10–12 Content and PDF: shared fact verification respecting editorial differences; render public PDF, detect overflow and compare visual baseline; assess tagging/language/reading order and screen-reader compatibility. Preserve three pages, do not claim PDF/UA without verification. Intentional visual changes require review.
- [ ] 13–14 Browser quality: website screenshot baselines/diffs, all project pages, representative Chromium/Firefox/WebKit. Keep routine PR suite proportionate; full cross-browser periodic/manual.
- [ ] 15–16 Security: Python dependency audit, container scan, actionlint/workflow security, action pinning and Dependabot review; review severity policy before gating; never publish private data in reports. Keep security jobs read-only unless necessary.
- [ ] 17–18 Performance: Lighthouse lab baseline, LCP/CLS and asset budgets, multiple runs; advisory until stable, then enforce justified regression thresholds. Distinguish lab metrics from field Core Web Vitals.
- [ ] 19–20 Deployment/monitoring: post-deploy smoke checks, bounded retry for Pages propagation, exact public PDF SHA-256 against validated deployment artifact, periodic external links and availability checks (transient external failures advisory).
- [ ] 21 Final optimisation: controlled cold/warm comparisons, selective parallelism, cache and artifact review, documentation and final report.

## Target execution

PR: shared build, schema/lint/tests/privacy, public/private CV, content, SEO, accessibility, Chromium, visual and performance checks as mature, dependency/security checks. Master: same blocking quality checks before deployment, then smoke tests. Scheduled/manual: extended browser matrix, external links, performance trends, vulnerability and container scans. Reuse build code via workflow_call; deploy only trusted master from the exact validated artifact. Do not introduce unconditional auto-merge or weaken branch protections. Keep production and preview checks distinct. Prefer GitHub Job Summary plus grouped quality-report, visual-regression, performance-report, security-report and monitoring-report artifacts; never include private CV or synthetic contacts. Keep existing public artifacts downloadable from PRs.

## Completion criteria

All planned interventions implemented or explicitly documented as deferred with rationale; all relevant CI green; actual deployed site verified; no residual project branches or open plan PRs; final measured baseline comparison and limitations documented. Stop and seek user input for substantive design changes, security/privacy policy changes, required settings/approval, or an inaccessible tool. Do not modify unrelated PRs. Before each iteration re-read master and open PRs, use expected head SHA and non-force ref updates; do not create duplicate work when a plan PR is active. If CI is pending, report or defer until next iteration rather than merge prematurely.

## Verified progress (2026-12-07)

Portfolio PR #47: PR run 47882731056 passed visual manifest comparison and accessibility baseline. Master run 47883422617 passed build, SEO, Chromium, PDF regression and deployment; visual comparison skipped on master. Cross-browser, extended visual coverage, PDF accessibility, security, performance and live smoke verification remain unverified.

Keep composite backlog items unchecked until every acceptance criterion is verified. Successful deployment workflow is not evidence of live endpoint verification.

Branch migration (2026-12-07): the default branch is now `main`. Operational references to `master` in this plan refer to `main` going forward; historical evidence retains its original branch name. Cross-browser PR #49 (run 47892163401) passed PR CI and was merged; scheduled/manual coverage and post-merge deployment verification remain outstanding.

2026-12-08: dependency audit PR #53 merged; run 47942322152 reported zero known vulnerabilities. Post-merge Pages workflow 48001935254 succeeded. Workflow security baseline introduced in a dedicated PR; findings and scanner execution still require validation. Container scanning, pinning and severity policy remain open.

2026-12-08: workflow security PR #54 merged at 47f1b914; zizmor run 48006166800 succeeded and post-merge publish 48007082247 succeeded. Findings still require triage. Container audit baseline proposed using the CI toolchain image selection logic; scanner version and report require CI validation. No severity gate yet.

2026-12-08: container audit PR #55 merged at da4d4dad; Trivy run 48010802187 completed all scan/report steps and post-merge publish 48011832452 succeeded. Finding triage and digest pinning remain open. Actionlint static workflow validation proposed as a blocking check; baseline requires CI validation.
