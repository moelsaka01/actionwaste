# actionwaste report: zakura-core/zakura

Last 30 days, 86 completed runs analysed (439 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 47 min (~$0.28 est.), 10.7% of analysed minutes
- **Estimated further savings (assumption-based):** 23.6 min (~$0.13 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Duplicate push + pull_request runs in 'Lint' | 25 | ~$0.15 | observed |
| 2 | Duplicate push + pull_request runs in 'Test Crate Build' | 8 | ~$0.05 | observed |
| 3 | Duplicate push + pull_request runs in 'Test Docker Config' | 8 | ~$0.05 | observed |
| 4 | Duplicate push + pull_request runs in 'Zakura E2E' | 4 | ~$0.02 | observed |
| 5 | Duplicate push + pull_request runs in 'Changelog fragments' | 2 | ~$0.01 | observed |
| 6 | Runs on changes that can't affect 'Zakura E2E' | 12 | ~$0.07 | estimated, HEURISTIC, confidence low |
| 7 | Dependency setup without a cache in '.github/workflows/tests-unit.yml' | 6.2 | ~$0.04 | estimated, confidence medium |
| 8 | Runs on changes that can't affect 'Changelog fragments' | 2 | ~$0.01 | estimated, HEURISTIC, confidence medium |
| 9 | Dependency setup without a cache in '.github/workflows/update-testnet-checkpoints.yml' | 1.2 | ~$0.00 | estimated, confidence medium |
| 10 | Runs on changes that can't affect 'Fuzz campaign check' | 1 | ~$0.01 | estimated, HEURISTIC, confidence low |
| 11 | Runs on changes that can't affect 'History growth' | 1 | ~$0.01 | estimated, HEURISTIC, confidence low |
| 12 | Dependency setup without a cache in '.github/workflows/docs-check.yml' | 0.2 | ~$0.00 | estimated, confidence medium |

## 1. Duplicate push + pull_request runs in 'Lint'

**Saves about 25 min (~$0.15 est.)** over this window. Type: observed. Workflow: `.github/workflows/lint.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/lint.yml
on:
  push:
    branches: [main]
  pull_request:
```

2 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': MSRV, fast lints, header conformance, lint success, rust checks, supply chain ran in push run #49218607668 and again in pull_request run #49218613046
- commit 014f909 on 'release/v1.10.0': MSRV, fast lints, header conformance, lint success, rust checks, supply chain ran in push run #49218541609 and again in pull_request run #49218544536

## 2. Duplicate push + pull_request runs in 'Test Crate Build'

**Saves about 8 min (~$0.05 est.)** over this window. Type: observed. Workflow: `.github/workflows/test-crates.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/test-crates.yml
on:
  push:
    branches: [main]
  pull_request:
```

2 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': Build crates, test crate build success ran in push run #49218607754 and again in pull_request run #49218613117
- commit 014f909 on 'release/v1.10.0': Build crates, test crate build success ran in push run #49218541577 and again in pull_request run #49218544498

## 3. Duplicate push + pull_request runs in 'Test Docker Config'

**Saves about 8 min (~$0.05 est.)** over this window. Type: observed. Workflow: `.github/workflows/test-docker.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/test-docker.yml
on:
  push:
    branches: [main]
  pull_request:
```

1 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit 014f909 on 'release/v1.10.0': Test Docker Config Success, Test Runtime Docker Image ran in push run #49218541652 and again in pull_request run #49218565870

## 4. Duplicate push + pull_request runs in 'Zakura E2E'

**Saves about 4 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/zakura-e2e.yml`

Paste this:

```yaml
# in .github/workflows/zakura-e2e.yml, on each duplicated job (detect zakura-relevant changes, zakura e2e success):
jobs:
  <job>:
    # run on push for in-repo branches; on pull_request only for forks
    if: github.event_name == 'push' || github.event.pull_request.head.repo.full_name != github.repository
```

2 commits ran these jobs under both triggers: detect zakura-relevant changes, zakura e2e success. Other jobs in this workflow run only once (the workflow already guards them with `github.event_name` conditions), so dropping the `push` trigger would be wrong here. Add a condition to just the duplicated job(s). This may be intentional (for example a job that publishes a PR preview), so check what it does before applying.

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': detect zakura-relevant changes, zakura e2e success ran in push run #49218607807 and again in pull_request run #49218613108
- commit 014f909 on 'release/v1.10.0': detect zakura-relevant changes, zakura e2e success ran in push run #49218541543 and again in pull_request run #49218544580

## 5. Duplicate push + pull_request runs in 'Changelog fragments'

**Saves about 2 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/changelog.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/changelog.yml
on:
  push:
    branches: [main]
  pull_request:
```

2 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit da225f9 on 'release/testnet-checkpoint-update': changelog fragment ran in push run #49218607790 and again in pull_request run #49218613166
- commit 014f909 on 'release/v1.10.0': changelog fragment ran in push run #49218541541 and again in pull_request run #49218544489

## 6. Runs on changes that can't affect 'Zakura E2E'

**Saves about 12 min (~$0.07 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/zakura-e2e.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/zakura-e2e.yml
on:
  push:
    paths-ignore:
      - '**.txt'
  pull_request:
    paths-ignore:
      - '**.txt'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs. The workflow mentions docs, so confidence is lowered.

Evidence:
- 2 of 4 runs with known changed files touched only docs/media files, e.g. crates/zakura-chain/src/parameters/checkpoint/test-checkpoints.txt

## 7. Dependency setup without a cache in '.github/workflows/tests-unit.yml'

**Saves about 6.2 min (~$0.04 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/tests-unit.yml`

Paste this:

```yaml
# in .github/workflows/tests-unit.yml
- uses: Swatinem/rust-cache@v2
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 6 executions of 4 setup/install step(s) took 9 min in total: `cargo test --locked -p zakura-chain reis` with no dependency cache; `cargo test --locked -p zakura-consensus ` with no dependency cache; `cargo test --locked -p zakura-state --fe` with no dependency cache; `cargo test --locked --profile planted -p` with no dependency cache

## 8. Runs on changes that can't affect 'Changelog fragments'

**Saves about 2 min (~$0.01 est.)** over this window. Type: estimated, HEURISTIC, confidence medium. Workflow: `.github/workflows/changelog.yml`

> **Heuristic finding, confidence medium.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/changelog.yml
on:
  push:
    paths-ignore:
      - '**.txt'
  pull_request:
    paths-ignore:
      - '**.txt'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 2 of 5 runs with known changed files touched only docs/media files, e.g. crates/zakura-chain/src/parameters/checkpoint/test-checkpoints.txt

## 9. Dependency setup without a cache in '.github/workflows/update-testnet-checkpoints.yml'

**Saves about 1.2 min (~$0.00 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/update-testnet-checkpoints.yml`

Paste this:

```yaml
# in .github/workflows/update-testnet-checkpoints.yml
- uses: Swatinem/rust-cache@v2
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 1 executions of 1 setup/install step(s) took 2 min in total: `cargo build --release --locked -p zakura` with no dependency cache

## 10. Runs on changes that can't affect 'Fuzz campaign check'

**Saves about 1 min (~$0.01 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/fuzz-campaign-check.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/fuzz-campaign-check.yml
on:
  push:
    paths-ignore:
      - '**.txt'
  pull_request:
    paths-ignore:
      - '**.txt'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 1 of 3 runs with known changed files touched only docs/media files, e.g. crates/zakura-chain/src/parameters/checkpoint/test-checkpoints.txt

## 11. Runs on changes that can't affect 'History growth'

**Saves about 1 min (~$0.01 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/history-growth.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/history-growth.yml
on:
  push:
    paths-ignore:
      - '**.txt'
  pull_request:
    paths-ignore:
      - '**.txt'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 1 of 1 runs with known changed files touched only docs/media files, e.g. crates/zakura-chain/src/parameters/checkpoint/test-checkpoints.txt

## 12. Dependency setup without a cache in '.github/workflows/docs-check.yml'

**Saves about 0.2 min (~$0.00 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/docs-check.yml`

Paste this:

```yaml
# in .github/workflows/docs-check.yml
- uses: actions/setup-node@v4
  with:
    node-version: <keep your version>
    cache: npm   # or yarn / pnpm
- uses: actions/cache@v4
  with:
    path: <package cache dir, e.g. ~/.npm or ~/.cache/pip>
    key: ${{ runner.os }}-deps-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-deps-
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 8 executions of 2 setup/install step(s) took 0 min in total: actions/setup-node without `cache`; `npm install -g markdownlint-cli` with no dependency cache

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
