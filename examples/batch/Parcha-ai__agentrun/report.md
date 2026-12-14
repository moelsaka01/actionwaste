# actionwaste report: Parcha-ai/agentrun

Last 30 days, 99 completed runs analysed (7,233 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

> Warning: Skipped run 49193269143: jobs unavailable (502).

## What you can save

- **Observed waste:** 14 min (~$0.08 est.), 0.2% of analysed minutes
- **Estimated further savings (assumption-based):** 63.1 min (~$0.36 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Flaky job 'test' | 8 | ~$0.05 | observed |
| 2 | Flaky job 'serve store on Postgres' | 6 | ~$0.04 | observed |
| 3 | Slow step 'Run pnpm --filter @parcha/agentrun-computer run test:docker' in job 'computer-docker' | 47.0 | ~$0.26 | estimated, confidence low |
| 4 | Runs on changes that can't affect 'Main check' | 9 | ~$0.05 | estimated, HEURISTIC, confidence low |
| 5 | Dependency setup without a cache in '.github/workflows/release-archives.yml' | 3.1 | ~$0.02 | estimated, confidence medium |
| 6 | Runs on changes that can't affect 'Cut a release' | 2 | ~$0.01 | estimated, HEURISTIC, confidence low |
| 7 | Dependency setup without a cache in '.github/workflows/release-cut.yml' | 1.0 | ~$0.01 | estimated, confidence medium |
| 8 | Dependency setup without a cache in '.github/workflows/stars-to-slack.yml' | 1.0 | ~$0.01 | estimated, confidence medium |

## 1. Flaky job 'test'

**Saves about 8 min (~$0.05 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, job 'test': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run pnpm run export:source
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 2 commit(s) where 'test' failed and then passed without code changes; usually failing in step 'Run pnpm run export:source'

## 2. Flaky job 'serve store on Postgres'

**Saves about 6 min (~$0.04 est.)** over this window. Type: observed. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# in .github/workflows/ci.yml, job 'serve store on Postgres': wrap the unstable step (stop-gap, then fix the root cause)
- name: The store's suite on Postgres
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'serve store on Postgres' failed and then passed without code changes; usually failing in step 'The store's suite on Postgres'

## 3. Slow step 'Run pnpm --filter @parcha/agentrun-computer run test:docker' in job 'computer-docker'

**Saves about 47.0 min (~$0.26 est.)** over this window. Type: estimated, confidence low. Workflow: `.github/workflows/ci.yml`

Paste this:

```yaml
# .github/workflows/ci.yml, job 'computer-docker'
# in the docker/build-push-action step
  with:
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

Docker builds can reuse layers through the GitHub cache backend (assumed ~50% faster on warm cache).

Evidence:
- median 3.2 min, 94 min total over 28 runs

## 4. Runs on changes that can't affect 'Main check'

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
- 1 of 12 runs with known changed files touched only docs/media files, e.g. changes/cloud-mcp-connections.md, docs/cloud.md, packages/agentrun/skills/agentrun-cli/references/scheduled-report.md

## 5. Dependency setup without a cache in '.github/workflows/release-archives.yml'

**Saves about 3.1 min (~$0.02 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/release-archives.yml`

Paste this:

```yaml
# in .github/workflows/release-archives.yml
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
- 90 executions of 2 setup/install step(s) took 4 min in total: actions/setup-node without `cache`; `npm install --global npm@11.21.0 "pnpm@$` with no dependency cache

## 6. Runs on changes that can't affect 'Cut a release'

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
- 1 of 12 runs with known changed files touched only docs/media files, e.g. changes/cloud-mcp-connections.md, docs/cloud.md, packages/agentrun/skills/agentrun-cli/references/scheduled-report.md

## 7. Dependency setup without a cache in '.github/workflows/release-cut.yml'

**Saves about 1.0 min (~$0.01 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/release-cut.yml`

Paste this:

```yaml
# in .github/workflows/release-cut.yml
- uses: actions/setup-node@v4
  with:
    node-version: <keep your version>
    cache: npm   # or yarn / pnpm
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 42 executions of 1 setup/install step(s) took 1 min in total: actions/setup-node without `cache`

## 8. Dependency setup without a cache in '.github/workflows/stars-to-slack.yml'

**Saves about 1.0 min (~$0.01 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/stars-to-slack.yml`

Paste this:

```yaml
# in .github/workflows/stars-to-slack.yml
- uses: actions/setup-node@v4
  with:
    node-version: <keep your version>
    cache: npm   # or yarn / pnpm
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 42 executions of 1 setup/install step(s) took 1 min in total: actions/setup-node without `cache`

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
