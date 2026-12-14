# actionwaste report: Parcha-ai/agentrun

Last 30 days, 100 completed runs analysed (7,233 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 5 min (~$0.03 est.), 0.1% of analysed minutes
- **Estimated further savings (assumption-based):** 14.3 min (~$0.09 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Flaky job 'console-e2e' | 5 | ~$0.03 | observed |
| 2 | Runs on changes that can't affect 'Main check' | 9 | ~$0.05 | estimated, HEURISTIC, confidence low |
| 3 | Runs on changes that can't affect 'Cut a release' | 2 | ~$0.01 | estimated, HEURISTIC, confidence low |
| 4 | Cache 'node-cache-macOS-arm64-pnpm' is written but almost never reused | 1.8 | ~$0.01 | estimated, confidence low |
| 5 | Cache 'node-cache-Linux-arm64-pnpm' is written but almost never reused | 1.5 | ~$0.01 | estimated, confidence low |

## 1. Flaky job 'console-e2e'

**Saves about 5 min (~$0.03 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, job 'console-e2e': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run pnpm run test:e2e
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'console-e2e' failed and then passed without code changes; usually failing in step 'Run pnpm run test:e2e'

## 2. Runs on changes that can't affect 'Main check'

**Saves about 9 min (~$0.05 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/main-check.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/main-check.yml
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
- 1 of 11 runs with known changed files touched only docs/media files, e.g. changes/cloud-mcp-connections.md, docs/cloud.md, packages/agentrun/skills/agentrun-cli/references/scheduled-report.md

## 3. Runs on changes that can't affect 'Cut a release'

**Saves about 2 min (~$0.01 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/release-cut.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/release-cut.yml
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
- 1 of 11 runs with known changed files touched only docs/media files, e.g. changes/cloud-mcp-connections.md, docs/cloud.md, packages/agentrun/skills/agentrun-cli/references/scheduled-report.md

## 4. Cache 'node-cache-macOS-arm64-pnpm' is written but almost never reused

**Saves about 1.8 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: node-cache-macOS-arm64-pnpm)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-node-cache-macOS-arm64-pnpm-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-node-cache-macOS-arm64-pnpm-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 6 of 7 caches with this key prefix were never read after being saved

## 5. Cache 'node-cache-Linux-arm64-pnpm' is written but almost never reused

**Saves about 1.5 min (~$0.01 est.)** over this window. Type: estimated, confidence low. Workflow: `(cache key: node-cache-Linux-arm64-pnpm)`

Paste this:

```yaml
- uses: actions/cache@v4
  with:
    path: <same path as today>
    key: ${{ runner.os }}-node-cache-Linux-arm64-pnpm-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-node-cache-Linux-arm64-pnpm-
```

Each entry that is never restored means a run that rebuilt everything. This usually means the key contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a `restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.

Evidence:
- 5 of 6 caches with this key prefix were never read after being saved

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
