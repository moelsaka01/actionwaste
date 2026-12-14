# actionwaste report: frostwire/frostwire

Last 30 days, 99 completed runs analysed (1,799 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 150 min (~$1.25 est.), 8.3% of analysed minutes
- **Estimated further savings (assumption-based):** 0.1 min (~$0.00 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Superseded runs in 'desktop tests' | 66 | ~$0.40 | observed |
| 2 | Superseded runs in 'android unit tests' | 53 | ~$0.32 | observed |
| 3 | Flaky job 'test' | 15 | ~$0.09 | observed |
| 4 | Superseded runs in 'Build' | 14 | ~$0.44 | observed |
| 5 | Flaky job 'Dependabot' | 3 | ~$0.02 | observed |
| 6 | Dependency setup without a cache in '.github/workflows/javadoc-coverage.yml' | 0.1 | ~$0.00 | estimated, confidence medium |

## 1. Superseded runs in 'desktop tests'

**Saves about 66 min (~$0.40 est.)** over this window. Type: observed. Workflow: `.github/workflows/tests.yml`

Paste this:

```yaml
# add at the top level of .github/workflows/tests.yml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.ref != 'refs/heads/master' }}
```

5 runs kept running after a newer push to the same branch/PR had already started the same workflow. A concurrency group cancels the older run. Default-branch pushes are excluded from the savings on purpose.

Evidence:
- run #49156547772 (push on 78) was still running when a newer push started run #49156590995
- run #49156590995 (push on 78) was still running when a newer push started run #49156872749
- run #49156872749 (push on 78) was still running when a newer push started run #49157700486
- run #49157700486 (push on 78) was still running when a newer push started run #49159199934

## 2. Superseded runs in 'android unit tests'

**Saves about 53 min (~$0.32 est.)** over this window. Type: observed. Workflow: `.github/workflows/android-unit-tests.yml`

Paste this:

```yaml
# add at the top level of .github/workflows/android-unit-tests.yml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.ref != 'refs/heads/master' }}
```

5 runs kept running after a newer push to the same branch/PR had already started the same workflow. A concurrency group cancels the older run. Default-branch pushes are excluded from the savings on purpose.

Evidence:
- run #49156547913 (push on 78) was still running when a newer push started run #49156591014
- run #49156591014 (push on 78) was still running when a newer push started run #49156872664
- run #49156872664 (push on 78) was still running when a newer push started run #49157700421
- run #49157700421 (push on 78) was still running when a newer push started run #49159199957

## 3. Flaky job 'test'

**Saves about 15 min (~$0.09 est.)** over this window. Type: observed. Workflow: `.github/workflows/tests.yml`

Paste this:

```yaml
# in .github/workflows/tests.yml, job 'test': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run tests
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 3 commit(s) where 'test' failed and then passed without code changes; usually failing in step 'Run tests'

## 4. Superseded runs in 'Build'

**Saves about 14 min (~$0.44 est.)** over this window. Type: observed. Workflow: `.github/workflows/desktop-build.yml`

Paste this:

```yaml
# add at the top level of .github/workflows/desktop-build.yml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: ${{ github.ref != 'refs/heads/master' }}
```

3 runs kept running after a newer push to the same branch/PR had already started the same workflow. A concurrency group cancels the older run. Default-branch pushes are excluded from the savings on purpose.

Evidence:
- run #49156547851 (push on 78) was still running when a newer push started run #49156591062
- run #49156591062 (push on 78) was still running when a newer push started run #49156872719
- run #49159200049 (push on 78) was still running when a newer push started run #49159428112

## 5. Flaky job 'Dependabot'

**Saves about 3 min (~$0.02 est.)** over this window. Type: observed. Workflow: `dynamic/dependabot/dependabot-updates`

Paste this:

```yaml
# in dynamic/dependabot/dependabot-updates, job 'Dependabot': wrap the unstable step (stop-gap, then fix the root cause)
- name: Run Dependabot
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'Dependabot' failed and then passed without code changes; usually failing in step 'Run Dependabot'

## 6. Dependency setup without a cache in '.github/workflows/javadoc-coverage.yml'

**Saves about 0.1 min (~$0.00 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/javadoc-coverage.yml`

Paste this:

```yaml
# in .github/workflows/javadoc-coverage.yml
- uses: actions/setup-java@v4
  with:
    distribution: <keep>
    java-version: <keep>
    cache: maven   # or gradle
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 3 executions of 1 setup/install step(s) took 0 min in total: actions/setup-java without `cache`

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
