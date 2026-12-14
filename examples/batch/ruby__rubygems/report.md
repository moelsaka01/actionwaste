# actionwaste report: ruby/rubygems

Last 30 days, 94 completed runs analysed (8,163 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 3 min (~$0.03 est.), 0.0% of analysed minutes
- **Estimated further savings (assumption-based):** 500.3 min (~$6.50 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Flaky job 'Rubygems on Windows' | 2 | ~$0.02 | observed |
| 2 | Flaky job 'All rubygems jobs pass' | 1 | ~$0.01 | observed |
| 3 | Dependency setup without a cache in '.github/workflows/ubuntu-lint.yml' | 153.8 | ~$2.09 | estimated, confidence medium |
| 4 | Dependency setup without a cache in '.github/workflows/install-rubygems.yml' | 91.1 | ~$1.16 | estimated, confidence medium |
| 5 | Dependency setup without a cache in '.github/workflows/realworld-bundler.yml' | 86.1 | ~$1.09 | estimated, confidence medium |
| 6 | Dependency setup without a cache in '.github/workflows/benchmark.yml' | 84.3 | ~$1.08 | estimated, confidence medium |
| 7 | Dependency setup without a cache in '.github/workflows/system-rubygems-bundler.yml' | 84.3 | ~$1.08 | estimated, confidence medium |
| 8 | Dependency setup without a cache in '.github/workflows/ruby-core.yml' | 0.7 | ~$0.00 | estimated, confidence medium |

## 1. Flaky job 'Rubygems on Windows'

**Saves about 2 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/rubygems.yml`

Paste this:

```yaml
# in .github/workflows/rubygems.yml, job 'Rubygems on Windows': wrap the unstable step (stop-gap, then fix the root cause)
- name: Install Dependencies
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'Rubygems on Windows' failed and then passed without code changes; usually failing in step 'Install Dependencies'

## 2. Flaky job 'All rubygems jobs pass'

**Saves about 1 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/rubygems.yml`

Paste this:

```yaml
# in .github/workflows/rubygems.yml, job 'All rubygems jobs pass': wrap the unstable step (stop-gap, then fix the root cause)
- name: check dependent jobs
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'All rubygems jobs pass' failed and then passed without code changes; usually failing in step 'check dependent jobs'

## 3. Dependency setup without a cache in '.github/workflows/ubuntu-lint.yml'

**Saves about 153.8 min (~$2.09 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/ubuntu-lint.yml`

Paste this:

```yaml
# in .github/workflows/ubuntu-lint.yml
- uses: astral-sh/setup-uv@v5
  with:
    enable-cache: true
- uses: actions/cache@v4
  with:
    path: <package cache dir, e.g. ~/.npm or ~/.cache/pip>
    key: ${{ runner.os }}-deps-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-deps-
- uses: ruby/setup-ruby@v1
  with:
    bundler-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 1238 executions of 3 setup/install step(s) took 220 min in total: astral-sh/setup-uv without `enable-cache`; `uv pip install -r .github/workflows/lint` with no dependency cache; ruby/setup-ruby without `bundler-cache`

## 4. Dependency setup without a cache in '.github/workflows/install-rubygems.yml'

**Saves about 91.1 min (~$1.16 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/install-rubygems.yml`

Paste this:

```yaml
# in .github/workflows/install-rubygems.yml
- uses: ruby/setup-ruby@v1
  with:
    bundler-cache: true
- uses: actions/cache@v4
  with:
    path: <package cache dir, e.g. ~/.npm or ~/.cache/pip>
    key: ${{ runner.os }}-deps-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-deps-
- uses: actions/setup-java@v4
  with:
    distribution: <keep>
    java-version: <keep>
    cache: maven   # or gradle
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 1150 executions of 7 setup/install step(s) took 130 min in total: ruby/setup-ruby without `bundler-cache`; `bundle install --help | grep -q BUNDLE-I` with no dependency cache; `sudo rm $(which man) && bundle install -` with no dependency cache; actions/setup-java without `cache`; `../bin/bundle install` with no dependency cache

## 5. Dependency setup without a cache in '.github/workflows/realworld-bundler.yml'

**Saves about 86.1 min (~$1.09 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/realworld-bundler.yml`

Paste this:

```yaml
# in .github/workflows/realworld-bundler.yml
- uses: ruby/setup-ruby@v1
  with:
    bundler-cache: true
- uses: actions/cache@v4
  with:
    path: <package cache dir, e.g. ~/.npm or ~/.cache/pip>
    key: ${{ runner.os }}-deps-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-deps-
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 931 executions of 2 setup/install step(s) took 123 min in total: ruby/setup-ruby without `bundler-cache`; `../../../../bin/bundle install` with no dependency cache

## 6. Dependency setup without a cache in '.github/workflows/benchmark.yml'

**Saves about 84.3 min (~$1.08 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/benchmark.yml`

Paste this:

```yaml
# in .github/workflows/benchmark.yml
- uses: ruby/setup-ruby@v1
  with:
    bundler-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 919 executions of 1 setup/install step(s) took 120 min in total: ruby/setup-ruby without `bundler-cache`

## 7. Dependency setup without a cache in '.github/workflows/system-rubygems-bundler.yml'

**Saves about 84.3 min (~$1.08 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/system-rubygems-bundler.yml`

Paste this:

```yaml
# in .github/workflows/system-rubygems-bundler.yml
- uses: ruby/setup-ruby@v1
  with:
    bundler-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 919 executions of 1 setup/install step(s) took 120 min in total: ruby/setup-ruby without `bundler-cache`

## 8. Dependency setup without a cache in '.github/workflows/ruby-core.yml'

**Saves about 0.7 min (~$0.00 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/ruby-core.yml`

Paste this:

```yaml
# in .github/workflows/ruby-core.yml
- uses: ruby/setup-ruby@v1
  with:
    bundler-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 56 executions of 1 setup/install step(s) took 1 min in total: ruby/setup-ruby without `bundler-cache`

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
