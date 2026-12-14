# actionwaste report: vuejs/core

Last 30 days, 202 completed runs analysed (424 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 26 min (~$0.16 est.), 6.1% of analysed minutes
- **Estimated further savings (assumption-based):** 11.2 min (~$0.07 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Duplicate push + pull_request runs in 'ci' | 22 | ~$0.13 | observed |
| 2 | Flaky job 'release' | 3 | ~$0.02 | observed |
| 3 | Flaky job 'test / e2e-test' | 1 | ~$0.01 | observed |
| 4 | Dependency setup without a cache in '.github/workflows/ci.yml' | 6.3 | ~$0.04 | estimated, confidence medium |
| 5 | Cache 'node-cache-Linux-x64-pnpm' is written but almost never reused | 1.9 | ~$0.01 | estimated, confidence low |
| 6 | Cache 'chromium' is written but almost never reused | 1.2 | ~$0.01 | estimated, confidence low |
| 7 | Cache 'node-cache-Windows-x64-pnpm' is written but almost never reused | 0.9 | ~$0.01 | estimated, confidence low |
| 8 | Cache 'playwright' is written but almost never reused | 0.9 | ~$0.01 | estimated, confidence low |

## 1. Duplicate push + pull_request runs in 'ci'

**Saves about 22 min (~$0.13 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, on each duplicated job (continuous-release):
jobs:
  <job>:
    # run on push for in-repo branches; on pull_request only for forks
    if: github.event_name == 'push' || github.event.pull_request.head.repo.full_name != github.repository
```

22 commits ran these jobs under both triggers: continuous-release. Other jobs in this workflow run only once (the workflow already guards them with `github.event_name` conditions), so dropping the `push` trigger would be wrong here. Add a condition to just the duplicated job(s). This may be intentional (for example a job that publishes a PR preview), so check what it does before applying.

Evidence:
- commit 5a29771 on 'edison1105/vapor-props-perf': continuous-release ran in push run #49225943257 and again in pull_request run #49225951356
- commit 6e1d158 on 'edison1105/vapor-slot-props': continuous-release ran in push run #49225943042 and again in pull_request run #49225949084
- commit 751a048 on 'edison1105/vapor-props-perf': continuous-release ran in push run #49224577164 and again in pull_request run #49224582872
- commit fd1eab1 on 'edison1105/vapor-props-perf': continuous-release ran in push run #49206334054 and again in pull_request run #49206438487

## 2. Flaky job 'release'

**Saves about 3 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/release.yml`

Paste this:

```yaml
# in .github/workflows/release.yml, job 'release': wrap the unstable step (stop-gap, then fix the root cause)
- name: Build and publish
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'release' failed and then passed without code changes; usually failing in step 'Build and publish'

## 3. Flaky job 'test / e2e-test'

**Saves about 1 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, job 'test / e2e-test': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run e2e tests
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'test / e2e-test' failed and then passed without code changes; usually failing in step 'Run e2e tests'

## 4. Dependency setup without a cache in '.github/workflows/ci.yml'

**Saves about 6.3 min (~$0.04 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml
- uses: actions/cache@v4
  with:
    path: <package cache dir, e.g. ~/.npm or ~/.cache/pip>
    key: ${{ runner.os }}-deps-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-deps-
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 50 executions of 1 setup/install step(s) took 9 min in total: `vpx pkg-pr-new publish --compact --pnpm ` with no dependency cache

## 5. Cache 'node-cache-Linux-x64-pnpm' is written but almost never reused

**Saves about 1.9 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: node-cache-Linux-x64-pnpm)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-node-cache-Linux-x64-pnpm-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-node-cache-Linux-x64-pnpm-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 13 of 14 caches with this key prefix were never read after being saved

## 6. Cache 'chromium' is written but almost never reused

**Saves about 1.2 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: chromium)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-chromium-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-chromium-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 8 of 11 caches with this key prefix were never read after being saved

## 7. Cache 'node-cache-Windows-x64-pnpm' is written but almost never reused

**Saves about 0.9 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: node-cache-Windows-x64-pnpm)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-node-cache-Windows-x64-pnpm-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-node-cache-Windows-x64-pnpm-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 6 of 6 caches with this key prefix were never read after being saved

## 8. Cache 'playwright' is written but almost never reused

**Saves about 0.9 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: playwright)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-playwright-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-playwright-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 6 of 6 caches with this key prefix were never read after being saved

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
