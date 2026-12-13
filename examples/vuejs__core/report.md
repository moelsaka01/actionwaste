# actionwaste report: vuejs/core

Last 30 days, 202 completed runs analysed (431 billable minutes). Generated 2026-12-13.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 201 min (~$1.41 est.), 46.6% of analysed minutes
- **Estimated further savings (assumption-based):** 6.3 min (~$0.04 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Duplicate push + pull_request runs in 'ci' | 198 | ~$1.39 | observed |
| 2 | Flaky job 'release' | 3 | ~$0.02 | observed |
| 3 | Cache 'node-cache-Linux-x64-pnpm' is written but almost never reused | 2.5 | ~$0.01 | estimated, confidence low |
| 4 | Cache 'chromium' is written but almost never reused | 1.4 | ~$0.01 | estimated, confidence low |
| 5 | Cache 'node-cache-Windows-x64-pnpm' is written but almost never reused | 1.2 | ~$0.01 | estimated, confidence low |
| 6 | Cache 'playwright' is written but almost never reused | 1.2 | ~$0.01 | estimated, confidence low |

## 1. Duplicate push + pull_request runs in 'ci'

**Saves about 198 min (~$1.39 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/ci.yml
on:
  push:
    branches: [main]
  pull_request:
```

26 commits were built twice, once for the branch push and once for the open pull request. Limit `push` to the default branch so branch pushes are only built through their PR.

Evidence:
- commit 93da09d on 'renovate/lint' ran as push (run #49105328066) and as pull_request
- commit 559a525 on 'renovate/lint' ran as push (run #49064090426) and as pull_request
- commit a511a9d on 'renovate/compiler' ran as push (run #49064075377) and as pull_request
- commit 37009e7 on 'renovate/major-compiler' ran as push (run #48993761240) and as pull_request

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

## 3. Cache 'node-cache-Linux-x64-pnpm' is written but almost never reused

**Saves about 2.5 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: node-cache-Linux-x64-pnpm)`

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
- 17 of 18 caches with this key prefix were never read after being saved

## 4. Cache 'chromium' is written but almost never reused

**Saves about 1.4 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: chromium)`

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
- 9 of 12 caches with this key prefix were never read after being saved

## 5. Cache 'node-cache-Windows-x64-pnpm' is written but almost never reused

**Saves about 1.2 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: node-cache-Windows-x64-pnpm)`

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
- 8 of 9 caches with this key prefix were never read after being saved

## 6. Cache 'playwright' is written but almost never reused

**Saves about 1.2 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: playwright)`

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
- 8 of 9 caches with this key prefix were never read after being saved

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
