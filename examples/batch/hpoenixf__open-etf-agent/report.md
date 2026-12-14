# actionwaste report: hpoenixf/open-etf-agent

Last 30 days, 100 completed runs analysed (908 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 54 min (~$0.32 est.), 5.9% of analysed minutes
- **Estimated further savings (assumption-based):** 130.3 min (~$1.32 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Superseded runs in 'PostgreSQL runtime qualification' | 29 | ~$0.17 | observed |
| 2 | Superseded runs in 'Verify' | 23 | ~$0.14 | observed |
| 3 | Flaky job 'quickstart / Quickstart · ubuntu-latest · Node 26.11.1' | 1 | ~$0.01 | observed |
| 4 | Flaky job 'publish' | 1 | ~$0.01 | observed |
| 5 | Dependency setup without a cache in '.github/workflows/postgres-jaeger.yml' | 29.6 | ~$0.31 | estimated, confidence medium |
| 6 | Dependency setup without a cache in '.github/workflows/postgres-runtime.yml' | 29.6 | ~$0.31 | estimated, confidence medium |
| 7 | Dependency setup without a cache in '.github/workflows/verify.yml' | 29.6 | ~$0.31 | estimated, confidence medium |
| 8 | Dependency setup without a cache in '.github/workflows/postgres-account.yml' | 22.5 | ~$0.27 | estimated, confidence medium |
| 9 | Runs on changes that can't affect 'Verify' | 19 | ~$0.11 | estimated, HEURISTIC, confidence low |

## 1. Superseded runs in 'PostgreSQL runtime qualification'

**Saves about 29 min (~$0.17 est.)** over this window. Type: observed. Workflow: `.github/workflows/postgres-runtime.yml`

Paste this:

```yaml
# add at the top level of .github/workflows/postgres-runtime.yml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}
```

8 runs kept running after a newer push to the same branch/PR had already started the same workflow. A concurrency group cancels the older run. Default-branch pushes are excluded from the savings on purpose.

Evidence:
- run #49216498837 (pull_request on wip/dot-pg-only-workspace) was still running when a newer push started run #49216934024
- run #49216934024 (pull_request on wip/dot-pg-only-workspace) was still running when a newer push started run #49217399261
- run #49217399261 (pull_request on wip/dot-pg-only-workspace) was still running when a newer push started run #49217757168
- run #49217757168 (pull_request on wip/dot-pg-only-workspace) was still running when a newer push started run #49218075555

## 2. Superseded runs in 'Verify'

**Saves about 23 min (~$0.14 est.)** over this window. Type: observed. Workflow: `.github/workflows/verify.yml`

Paste this:

```yaml
# add at the top level of .github/workflows/verify.yml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}
```

3 runs kept running after a newer push to the same branch/PR had already started the same workflow. A concurrency group cancels the older run. Default-branch pushes are excluded from the savings on purpose.

Evidence:
- run #49217757047 (pull_request on wip/dot-pg-only-workspace) was still running when a newer push started run #49218075531
- run #49218075531 (pull_request on wip/dot-pg-only-workspace) was still running when a newer push started run #49218285522
- run #49223457838 (pull_request on wip/dot-pg-only-workspace) was still running when a newer push started run #49223572996

## 3. Flaky job 'quickstart / Quickstart · ubuntu-latest · Node 26.11.1'

**Saves about 1 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/release.yml`

Paste this:

```yaml
# in .github/workflows/release.yml, job 'quickstart / Quickstart · ubuntu-latest · Node 26.11.1': wrap the unstable step (stop-gap, then fix the root cause)
- name: Build and extract the real release archive without dev dependencies
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'quickstart / Quickstart · ubuntu-latest · Node 26.11.1' failed and then passed without code changes; usually failing in step 'Build and extract the real release archive without dev dependencies'

## 4. Flaky job 'publish'

**Saves about 1 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/release.yml`

Paste this:

```yaml
# in .github/workflows/release.yml, job 'publish': wrap the unstable step (stop-gap, then fix the root cause)
- name: Verify owner merge and publish once
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'publish' failed and then passed without code changes; usually failing in step 'Verify owner merge and publish once'

## 5. Dependency setup without a cache in '.github/workflows/postgres-jaeger.yml'

**Saves about 29.6 min (~$0.31 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/postgres-jaeger.yml`

Paste this:

```yaml
# in .github/workflows/postgres-jaeger.yml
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
- 674 executions of 2 setup/install step(s) took 42 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 6. Dependency setup without a cache in '.github/workflows/postgres-runtime.yml'

**Saves about 29.6 min (~$0.31 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/postgres-runtime.yml`

Paste this:

```yaml
# in .github/workflows/postgres-runtime.yml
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
- 674 executions of 2 setup/install step(s) took 42 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 7. Dependency setup without a cache in '.github/workflows/verify.yml'

**Saves about 29.6 min (~$0.31 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/verify.yml`

Paste this:

```yaml
# in .github/workflows/verify.yml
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
- 674 executions of 2 setup/install step(s) took 42 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 8. Dependency setup without a cache in '.github/workflows/postgres-account.yml'

**Saves about 22.5 min (~$0.27 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/postgres-account.yml`

Paste this:

```yaml
# in .github/workflows/postgres-account.yml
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
- 399 executions of 2 setup/install step(s) took 32 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 9. Runs on changes that can't affect 'Verify'

**Saves about 19 min (~$0.11 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/verify.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/verify.yml
on:
  push:
    paths-ignore:
      - '**.md'
  pull_request:
    paths-ignore:
      - '**.md'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 1 of 7 runs with known changed files touched only docs/media files, e.g. README.md, README.zh-CN.md

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
