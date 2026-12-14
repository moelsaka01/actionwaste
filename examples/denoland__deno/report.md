# actionwaste report: denoland/deno

Last 30 days, 139 completed runs analysed (46,012 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 253 min (~$6.59 est.), 0.5% of analysed minutes
- **Estimated further savings (assumption-based):** 77.6 min (~$1.33 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Flaky job 'test specs' | 92 | ~$3.44 | observed |
| 2 | Flaky job 'test integration' | 70 | ~$1.37 | observed |
| 3 | Flaky job 'test node_compat' | 60 | ~$1.60 | observed |
| 4 | Flaky job 'test' | 31 | ~$0.19 | observed |
| 5 | Dependency setup without a cache in '.github/workflows/npm_publish.generated.yml' | 77.3 | ~$1.32 | estimated, confidence medium |
| 6 | Dependency setup without a cache in '.github/workflows/node_compat_test.generated.yml' | 0.3 | ~$0.01 | estimated, confidence medium |

## 1. Flaky job 'test specs'

**Saves about 92 min (~$3.44 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.generated.yml`

Paste this:

```yaml
# in .github/workflows/ci.generated.yml, job 'test specs': wrap the unstable step (stop-gap, then fix the root cause)
- name: Test (debug)
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 4 commit(s) where 'test specs' failed and then passed without code changes; usually failing in step 'Test (debug)'

## 2. Flaky job 'test integration'

**Saves about 70 min (~$1.37 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.generated.yml`

Paste this:

```yaml
# in .github/workflows/ci.generated.yml, job 'test integration': wrap the unstable step (stop-gap, then fix the root cause)
- name: Test (debug)
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 7 commit(s) where 'test integration' failed and then passed without code changes; usually failing in step 'Test (debug)'

## 3. Flaky job 'test node_compat'

**Saves about 60 min (~$1.60 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.generated.yml`

Paste this:

```yaml
# in .github/workflows/ci.generated.yml, job 'test node_compat': wrap the unstable step (stop-gap, then fix the root cause)
- name: Test (debug)
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 2 commit(s) where 'test node_compat' failed and then passed without code changes; usually failing in step 'Test (debug)'

## 4. Flaky job 'test'

**Saves about 31 min (~$0.19 est.)** over this window. Type: observed. Workflow: `.github/workflows/node_compat_test.generated.yml`

Paste this:

```yaml
# in .github/workflows/node_compat_test.generated.yml, job 'test': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run tests
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 4 commit(s) where 'test' failed and then passed without code changes; usually failing in step 'Run tests'

## 5. Dependency setup without a cache in '.github/workflows/npm_publish.generated.yml'

**Saves about 77.3 min (~$1.32 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/npm_publish.generated.yml`

Paste this:

```yaml
# in .github/workflows/npm_publish.generated.yml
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
- 1930 executions of 4 setup/install step(s) took 110 min in total: actions/setup-node without `cache`; `npm install -g pnpm` with no dependency cache; `npm install -g deno@${{ steps.publish-ve` with no dependency cache

## 6. Dependency setup without a cache in '.github/workflows/node_compat_test.generated.yml'

**Saves about 0.3 min (~$0.01 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/node_compat_test.generated.yml`

Paste this:

```yaml
# in .github/workflows/node_compat_test.generated.yml
- uses: actions/setup-python@v5
  with:
    python-version: <keep your version>
    cache: pip   # or pipenv / poetry
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 29 executions of 1 setup/install step(s) took 0 min in total: actions/setup-python without `cache`

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
