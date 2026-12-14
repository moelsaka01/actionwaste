# actionwaste report: ruby/rubygems

Last 30 days, 97 completed runs analysed (8,783 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 3 min (~$0.03 est.), 0.0% of analysed minutes
- **Estimated further savings (assumption-based):** 345.7 min (~$4.52 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Flaky job 'Rubygems on Windows (jruby)' | 2 | ~$0.02 | observed |
| 2 | Flaky job 'All rubygems jobs pass' | 1 | ~$0.01 | observed |
| 3 | Dependency setup without a cache in '.github/workflows/ubuntu-lint.yml' | 160.5 | ~$2.16 | estimated, confidence medium |
| 4 | Dependency setup without a cache in '.github/workflows/install-rubygems.yml' | 95.2 | ~$1.22 | estimated, confidence medium |
| 5 | Dependency setup without a cache in '.github/workflows/realworld-bundler.yml' | 90.0 | ~$1.14 | estimated, confidence medium |

## 1. Flaky job 'Rubygems on Windows (jruby)'

**Saves about 2 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/rubygems.yml`

Paste this:

```yaml
# in .github/workflows/rubygems.yml, job 'Rubygems on Windows (jruby)': wrap the unstable step (stop-gap, then fix the root cause)
- name: Install Dependencies
  uses: nick-fields/retry@v3
  with:
    timeout_minutes: 10
    max_attempts: 2
    command: <the command from the original step>
```

These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap (and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.

Evidence:
- 1 commit(s) where 'Rubygems on Windows (jruby)' failed and then passed without code changes; usually failing in step 'Install Dependencies'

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

**Saves about 160.5 min (~$2.16 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/ubuntu-lint.yml`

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
- 1271 executions of 3 setup/install step(s) took 229 min in total: astral-sh/setup-uv without `enable-cache`; `uv pip install -r .github/workflows/lint` with no dependency cache; ruby/setup-ruby without `bundler-cache`

## 4. Dependency setup without a cache in '.github/workflows/install-rubygems.yml'

**Saves about 95.2 min (~$1.22 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/install-rubygems.yml`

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
- 1182 executions of 7 setup/install step(s) took 136 min in total: ruby/setup-ruby without `bundler-cache`; `bundle install --help | grep -q BUNDLE-I` with no dependency cache; `sudo rm $(which man) && bundle install -` with no dependency cache; actions/setup-java without `cache`; `../bin/bundle install` with no dependency cache

## 5. Dependency setup without a cache in '.github/workflows/realworld-bundler.yml'

**Saves about 90.0 min (~$1.14 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/realworld-bundler.yml`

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
- 960 executions of 2 setup/install step(s) took 129 min in total: ruby/setup-ruby without `bundler-cache`; `../../../../bin/bundle install` with no dependency cache

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
