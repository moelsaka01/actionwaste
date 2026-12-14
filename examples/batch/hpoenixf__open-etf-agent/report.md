# actionwaste report: hpoenixf/open-etf-agent

Last 30 days, 100 completed runs analysed (1,103 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 42 min (~$0.25 est.), 3.8% of analysed minutes
- **Estimated further savings (assumption-based):** 215.3 min (~$2.10 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Superseded runs in 'Verify' | 23 | ~$0.14 | observed |
| 2 | Flaky job 'Runtime tests' | 10 | ~$0.06 | observed |
| 3 | Superseded runs in 'PostgreSQL runtime qualification' | 9 | ~$0.05 | observed |
| 4 | Flaky job 'publish' | 1 | ~$0.01 | observed |
| 5 | Runs on changes that can't affect 'Verify' | 58 | ~$0.35 | estimated, HEURISTIC, confidence medium |
| 6 | Dependency setup without a cache in '.github/workflows/postgres-jaeger.yml' | 35.1 | ~$0.37 | estimated, confidence medium |
| 7 | Dependency setup without a cache in '.github/workflows/postgres-runtime.yml' | 35.1 | ~$0.37 | estimated, confidence medium |
| 8 | Dependency setup without a cache in '.github/workflows/verify.yml' | 35.1 | ~$0.37 | estimated, confidence medium |
| 9 | Dependency setup without a cache in '.github/workflows/postgres-account.yml' | 26.1 | ~$0.32 | estimated, confidence medium |
| 10 | Dependency setup without a cache in '.github/workflows/quickstart.yml' | 25.9 | ~$0.32 | estimated, confidence medium |

## 1. Superseded runs in 'Verify'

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
- run #49217757047 (pull_request on 219) was still running when a newer push started run #49218075531
- run #49218075531 (pull_request on 219) was still running when a newer push started run #49218285522
- run #49184326309 (pull_request on wip/dot-v120-responses-governance-integration) was still running when a newer push started run #49185147884

## 2. Flaky job 'Runtime tests'

**Saves about 10 min (~$0.06 est.)** over this window. Type: observed. Workflow: `.github/workflows/verify.yml`

Paste this:

```yaml
# in .github/workflows/verify.yml, job 'Runtime tests': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run one isolated runtime shard
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 5 commit(s) where 'Runtime tests' failed and then passed without code changes; usually failing in step 'Run one isolated runtime shard'

## 3. Superseded runs in 'PostgreSQL runtime qualification'

**Saves about 9 min (~$0.05 est.)** over this window. Type: observed. Workflow: `.github/workflows/postgres-runtime.yml`

Paste this:

```yaml
# add at the top level of .github/workflows/postgres-runtime.yml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}
```

4 runs kept running after a newer push to the same branch/PR had already started the same workflow. A concurrency group cancels the older run. Default-branch pushes are excluded from the savings on purpose.

Evidence:
- run #49216498837 (pull_request on 219) was still running when a newer push started run #49216934024
- run #49216934024 (pull_request on 219) was still running when a newer push started run #49217399261
- run #49217399261 (pull_request on 219) was still running when a newer push started run #49217757168
- run #49217757168 (pull_request on 219) was still running when a newer push started run #49218075555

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

## 5. Runs on changes that can't affect 'Verify'

**Saves about 58 min (~$0.35 est.)** over this window. Type: estimated, HEURISTIC, confidence medium. Workflow: `.github/workflows/verify.yml`

> **Heuristic finding, confidence medium.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/verify.yml
on:
  push:
    paths-ignore:
      - '**.md'
      - 'docs/**'
  pull_request:
    paths-ignore:
      - '**.md'
      - 'docs/**'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 3 of 15 runs with known changed files touched only docs/media files, e.g. README.md, README.zh-CN.md, docs/plan/engineering-lab-roadmap.md, docs/plan/engineering-lab-roadmap.zh-CN.md

## 6. Dependency setup without a cache in '.github/workflows/postgres-jaeger.yml'

**Saves about 35.1 min (~$0.37 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/postgres-jaeger.yml`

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
- 809 executions of 2 setup/install step(s) took 50 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 7. Dependency setup without a cache in '.github/workflows/postgres-runtime.yml'

**Saves about 35.1 min (~$0.37 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/postgres-runtime.yml`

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
- 809 executions of 2 setup/install step(s) took 50 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 8. Dependency setup without a cache in '.github/workflows/verify.yml'

**Saves about 35.1 min (~$0.37 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/verify.yml`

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
- 809 executions of 2 setup/install step(s) took 50 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 9. Dependency setup without a cache in '.github/workflows/postgres-account.yml'

**Saves about 26.1 min (~$0.32 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/postgres-account.yml`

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
- 461 executions of 2 setup/install step(s) took 37 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts --no-audit --no-` with no dependency cache

## 10. Dependency setup without a cache in '.github/workflows/quickstart.yml'

**Saves about 25.9 min (~$0.32 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/quickstart.yml`

Paste this:

```yaml
# in .github/workflows/quickstart.yml
- uses: actions/setup-node@v4
  with:
    node-version: <keep your version>
    cache: npm   # or yarn / pnpm
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 454 executions of 1 setup/install step(s) took 37 min in total: actions/setup-node without `cache`

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
