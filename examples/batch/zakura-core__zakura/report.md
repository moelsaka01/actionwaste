# actionwaste report: zakura-core/zakura

Last 30 days, 89 completed runs analysed (1,403 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 27 min (~$0.16 est.), 1.9% of analysed minutes
- **Estimated further savings (assumption-based):** 8.5 min (~$0.05 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Duplicate push + pull_request runs in 'Lint' | 13 | ~$0.08 | observed |
| 2 | Flaky job 'zcashd-compat regtest suite (core pool)' | 7 | ~$0.04 | observed |
| 3 | Duplicate push + pull_request runs in 'Test Crate Build' | 4 | ~$0.02 | observed |
| 4 | Duplicate push + pull_request runs in 'Zakura E2E' | 2 | ~$0.01 | observed |
| 5 | Duplicate push + pull_request runs in 'Changelog fragments' | 1 | ~$0.01 | observed |
| 6 | Dependency setup without a cache in '.github/workflows/tests-unit.yml' | 8.5 | ~$0.05 | estimated, confidence medium |

## 1. Duplicate push + pull_request runs in 'Lint'

**Saves about 13 min (~$0.08 est.)** over this window. Type: observed. Workflow: `.github/workflows/lint.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/lint.yml
on:
  push:
    branches: [main]
  pull_request:
```

1 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': MSRV, fast lints, header conformance, lint success, rust checks, supply chain ran in push run #49218607668 and again in pull_request run #49218613046

## 2. Flaky job 'zcashd-compat regtest suite (core pool)'

**Saves about 7 min (~$0.04 est.)** over this window. Type: observed. Workflow: `.github/workflows/zcashd-compat-regtest.yml`

Paste this:

```yaml
# in .github/workflows/zcashd-compat-regtest.yml, job 'zcashd-compat regtest suite (core pool)': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run zcashd-compat regtest suite
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'zcashd-compat regtest suite (core pool)' failed and then passed without code changes; usually failing in step 'Run zcashd-compat regtest suite'

## 3. Duplicate push + pull_request runs in 'Test Crate Build'

**Saves about 4 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/test-crates.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/test-crates.yml
on:
  push:
    branches: [main]
  pull_request:
```

1 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': Build crates, test crate build success ran in push run #49218607754 and again in pull_request run #49218613117

## 4. Duplicate push + pull_request runs in 'Zakura E2E'

**Saves about 2 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/zakura-e2e.yml`

Paste this:

```yaml
# in .github/workflows/zakura-e2e.yml, on each duplicated job (detect zakura-relevant changes, zakura e2e success):
jobs:
  <job>:
    # run on push for in-repo branches; on pull_request only for forks
    if: github.event_name == 'push' || github.event.pull_request.head.repo.full_name != github.repository
```

1 commits ran these jobs under both triggers: detect zakura-relevant changes, zakura e2e success. Other jobs in this workflow run only once (the workflow already guards them with `github.event_name` conditions), so dropping the `push` trigger would be wrong here. Add a condition to just the duplicated job(s). This may be intentional (for example a job that publishes a PR preview), so check what it does before applying.

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': detect zakura-relevant changes, zakura e2e success ran in push run #49218607807 and again in pull_request run #49218613108

## 5. Duplicate push + pull_request runs in 'Changelog fragments'

**Saves about 1 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/changelog.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/changelog.yml
on:
  push:
    branches: [main]
  pull_request:
```

1 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': changelog fragment ran in push run #49218607790 and again in pull_request run #49218613166

## 6. Dependency setup without a cache in '.github/workflows/tests-unit.yml'

**Saves about 8.5 min (~$0.05 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/tests-unit.yml`

Paste this:

```yaml
# in .github/workflows/tests-unit.yml
- uses: Swatinem/rust-cache@v2
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 7 executions of 4 setup/install step(s) took 12 min in total: `cargo test --locked -p zakura-chain reis` with no dependency cache; `cargo test --locked -p zakura-consensus ` with no dependency cache; `cargo test --locked -p zakura-state --fe` with no dependency cache; `cargo test --locked --profile planted -p` with no dependency cache

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
