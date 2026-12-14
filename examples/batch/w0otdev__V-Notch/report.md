# actionwaste report: w0otdev/V-Notch

Last 30 days, 100 completed runs analysed (1,300 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 260 min (~$2.29 est.), 20.0% of analysed minutes
- **Estimated further savings (assumption-based):** 124.2 min (~$1.17 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Duplicate push + pull_request runs in 'CI' | 233 | ~$2.03 | observed |
| 2 | Flaky job 'Windows tests (shard 1/4)' | 20 | ~$0.20 | observed |
| 3 | Flaky job 'Windows tests (shard 2/4)' | 6 | ~$0.06 | observed |
| 4 | Flaky job 'validate' | 2 | ~$0.01 | observed |
| 5 | Runs on changes that can't affect 'CI' | 119 | ~$1.14 | estimated, HEURISTIC, confidence medium |
| 6 | Cache 'ci-success-v1' is written but almost never reused | 5.2 | ~$0.03 | estimated, confidence low |

## 1. Duplicate push + pull_request runs in 'CI'

**Saves about 233 min (~$2.03 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/ci.yml
on:
  push:
    branches: [master]
  pull_request:
```

19 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit 5f246c6 on 'development': Build tested native artifact, CodeQL security analysis, Secrets and pipeline checks, Windo ran in push run #48988124054 and again in pull_request run #48988127988
- commit b9f128b on 'development': Build tested native artifact, CodeQL security analysis, Secrets and pipeline checks, Windo ran in push run #48974823297 and again in pull_request run #48974827290
- commit cd402de on 'development': Build tested native artifact, CodeQL security analysis, Secrets and pipeline checks, valid ran in push run #48959947786 and again in pull_request run #48959952709
- commit 5d04b32 on 'development': Build tested native artifact, CodeQL security analysis, Secrets and pipeline checks, valid ran in push run #48959548000 and again in pull_request run #48959551675

## 2. Flaky job 'Windows tests (shard 1/4)'

**Saves about 20 min (~$0.20 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, job 'Windows tests (shard 1/4)': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run unit test shard 1
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'Windows tests (shard 1/4)' failed and then passed without code changes; usually failing in step 'Run unit test shard 1'

## 3. Flaky job 'Windows tests (shard 2/4)'

**Saves about 6 min (~$0.06 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, job 'Windows tests (shard 2/4)': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run unit test shard 2
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'Windows tests (shard 2/4)' failed and then passed without code changes; usually failing in step 'Run unit test shard 2'

## 4. Flaky job 'validate'

**Saves about 2 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, job 'validate': wrap the unstable step (stop-gap, then fix the root cause)
- name: Require all applicable checks
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'validate' failed and then passed without code changes; usually failing in step 'Require all applicable checks'

## 5. Runs on changes that can't affect 'CI'

**Saves about 119 min (~$1.14 est.)** over this window. Type: estimated, HEURISTIC, confidence medium. Workflow: `.github/workflows/ci.yml`

> **Heuristic finding, confidence medium.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/ci.yml
on:
  push:
    paths-ignore:
      - 'docs/**'
  pull_request:
    paths-ignore:
      - 'docs/**'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 2 of 39 runs with known changed files touched only docs/media files, e.g. docs/PRIVACY_POLICY.md, docs/PRIVACY_POLICY_VI.md, docs/TERMS_OF_SERVICE.md, docs/TERMS_OF_SERVICE_VI.md

## 6. Cache 'ci-success-v1' is written but almost never reused

**Saves about 5.2 min (~$0.03 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: ci-success-v1)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-ci-success-v1-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-ci-success-v1-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 24 of 24 caches with this key prefix were never read after being saved

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
