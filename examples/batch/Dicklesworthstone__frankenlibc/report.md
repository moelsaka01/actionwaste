# actionwaste report: Dicklesworthstone/frankenlibc

Last 30 days, 100 completed runs analysed (839 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 14 min (~$0.08 est.), 1.7% of analysed minutes
- **Estimated further savings (assumption-based):** 11.6 min (~$0.07 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Flaky job 'execute' | 7 | ~$0.04 | observed |
| 2 | Flaky job 'execute' | 4 | ~$0.02 | observed |
| 3 | Flaky job 'stdio-regressions' | 3 | ~$0.02 | observed |
| 4 | Dependency setup without a cache in '.github/workflows/legacy-host-dns.yml' | 9.6 | ~$0.06 | estimated, confidence medium |
| 5 | Runs on changes that can't affect 'FrankenLibC CI' | 2 | ~$0.01 | estimated, HEURISTIC, confidence low |

## 1. Flaky job 'execute'

**Saves about 7 min (~$0.04 est.)** over this window. Type: observed. Workflow: `.github/workflows/native-global-scope.yml`

Paste this:

```yaml
# in .github/workflows/native-global-scope.yml, job 'execute': wrap the unstable step (stop-gap, then fix the root cause)
- name: Compile all focused contracts without hiding later targets
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'execute' failed and then passed without code changes; usually failing in step 'Compile all focused contracts without hiding later targets'

## 2. Flaky job 'execute'

**Saves about 4 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/native-size-relocations.yml`

Paste this:

```yaml
# in .github/workflows/native-size-relocations.yml, job 'execute': wrap the unstable step (stop-gap, then fix the root cause)
- name: Compile the native loader contract
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'execute' failed and then passed without code changes; usually failing in step 'Compile the native loader contract'

## 3. Flaky job 'stdio-regressions'

**Saves about 3 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/stdio-file-layout.yml`

Paste this:

```yaml
# in .github/workflows/stdio-file-layout.yml, job 'stdio-regressions': wrap the unstable step (stop-gap, then fix the root cause)
- name: Recover from line-input allocation failure under real memory pressure
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'stdio-regressions' failed and then passed without code changes; usually failing in step 'Recover from line-input allocation failure under real memory pressure'

## 4. Dependency setup without a cache in '.github/workflows/legacy-host-dns.yml'

**Saves about 9.6 min (~$0.06 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/legacy-host-dns.yml`

Paste this:

```yaml
# in .github/workflows/legacy-host-dns.yml
- uses: Swatinem/rust-cache@v2
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 7 executions of 1 setup/install step(s) took 14 min in total: `cargo build --release -p frankenlibc-abi` with no dependency cache

## 5. Runs on changes that can't affect 'FrankenLibC CI'

**Saves about 2 min (~$0.01 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/ci.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/ci.yml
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
- 1 of 25 runs with known changed files touched only docs/media files, e.g. README.md

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
