# actionwaste report: astral-sh/ruff

Last 30 days, 246 completed runs analysed (8,584 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 8 min (~$0.44 est.), 0.1% of analysed minutes
- **Estimated further savings (assumption-based):** 14.6 min (~$0.09 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Flaky job 'cargo test (namespace-profile-macos-15)' | 7 | ~$0.43 | observed |
| 2 | Flaky job 'all required checks passed' | 1 | ~$0.01 | observed |
| 3 | Dependency setup without a cache in '.github/workflows/publish-ty-playground.yml' | 8.6 | ~$0.05 | estimated, confidence medium |
| 4 | Cache 'prek' is written but almost never reused | 1.9 | ~$0.01 | estimated, confidence low |
| 5 | Cache 'codspeed-instruments-simulation-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1' is written but almost never reused | 1.1 | ~$0.01 | estimated, confidence low |
| 6 | Cache 'codspeed-instruments-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1' is written but almost never reused | 1.1 | ~$0.01 | estimated, confidence low |
| 7 | Cache 'codspeed-instruments-simulation-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1' is written but almost never reused | 1.1 | ~$0.01 | estimated, confidence low |
| 8 | Cache 'v0-rust-typing_conformance-Linux-x64-7afd887f-5200f8b6' is written but almost never reused | 0.8 | ~$0.00 | estimated, confidence low |

## 1. Flaky job 'cargo test (namespace-profile-macos-15)'

**Saves about 7 min (~$0.43 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yaml`

Paste this:

```yaml
# in .github/workflows/ci.yaml, job 'cargo test (namespace-profile-macos-15)': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run tests
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 2 commit(s) where 'cargo test (namespace-profile-macos-15)' failed and then passed without code changes; usually failing in step 'Run tests'

## 2. Flaky job 'all required checks passed'

**Saves about 1 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yaml`

Paste this:

```yaml
# in .github/workflows/ci.yaml, job 'all required checks passed': wrap the unstable step (stop-gap, then fix the root cause)
- name: Check required jobs passed
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'all required checks passed' failed and then passed without code changes; usually failing in step 'Check required jobs passed'

## 3. Dependency setup without a cache in '.github/workflows/publish-ty-playground.yml'

**Saves about 8.6 min (~$0.05 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/publish-ty-playground.yml`

Paste this:

```yaml
# in .github/workflows/publish-ty-playground.yml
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
- 112 executions of 3 setup/install step(s) took 12 min in total: actions/setup-node without `cache`; `npm ci --ignore-scripts` with no dependency cache

## 4. Cache 'prek' is written but almost never reused

**Saves about 1.9 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: prek)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-prek-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-prek-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 14 of 17 caches with this key prefix were never read after being saved

## 5. Cache 'codspeed-instruments-simulation-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1' is written but almost never reused

**Saves about 1.1 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: codspeed-instruments-simulation-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-codspeed-instruments-simulation-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-codspeed-instruments-simulation-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 8 of 9 caches with this key prefix were never read after being saved

## 6. Cache 'codspeed-instruments-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1' is written but almost never reused

**Saves about 1.1 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: codspeed-instruments-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-codspeed-instruments-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-codspeed-instruments-memory-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 8 of 11 caches with this key prefix were never read after being saved

## 7. Cache 'codspeed-instruments-simulation-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1' is written but almost never reused

**Saves about 1.1 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: codspeed-instruments-simulation-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-codspeed-instruments-simulation-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-codspeed-instruments-simulation-ubuntu-24.04-X64-6.17.0-1019-aws-5.8.1-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 8 of 11 caches with this key prefix were never read after being saved

## 8. Cache 'v0-rust-typing_conformance-Linux-x64-7afd887f-5200f8b6' is written but almost never reused

**Saves about 0.8 min (~$0.00 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: v0-rust-typing_conformance-Linux-x64-7afd887f-5200f8b6)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-v0-rust-typing_conformance-Linux-x64-7afd887f-5200f8b6-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-v0-rust-typing_conformance-Linux-x64-7afd887f-5200f8b6-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 6 of 7 caches with this key prefix were never read after being saved

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
