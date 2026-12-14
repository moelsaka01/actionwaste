# actionwaste report: opengeos/anymap-ts

Last 30 days, 100 completed runs analysed (505 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 0 min (~$0.00 est.), 0.0% of analysed minutes
- **Estimated further savings (assumption-based):** 175.6 min (~$3.62 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Dependency setup without a cache in '.github/workflows/ubuntu.yml' | 39.1 | ~$0.86 | estimated, confidence medium |
| 2 | Dependency setup without a cache in '.github/workflows/e2e.yml' | 38.5 | ~$0.86 | estimated, confidence medium |
| 3 | Dependency setup without a cache in '.github/workflows/macos.yml' | 38.5 | ~$0.86 | estimated, confidence medium |
| 4 | Dependency setup without a cache in '.github/workflows/windows.yml' | 38.5 | ~$0.86 | estimated, confidence medium |
| 5 | Dependency setup without a cache in '.github/workflows/docs-build.yml' | 10.5 | ~$0.09 | estimated, confidence medium |
| 6 | Dependency setup without a cache in '.github/workflows/docs.yml' | 10.5 | ~$0.09 | estimated, confidence medium |

## 1. Dependency setup without a cache in '.github/workflows/ubuntu.yml'

**Saves about 39.1 min (~$0.86 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/ubuntu.yml`

Paste this:

```yaml
# in .github/workflows/ubuntu.yml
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
- uses: astral-sh/setup-uv@v5
  with:
    enable-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 297 executions of 4 setup/install step(s) took 56 min in total: actions/setup-node without `cache`; `npm install --legacy-peer-deps` with no dependency cache; astral-sh/setup-uv without `enable-cache`; `uv pip install pytest pytest-cov nbmake ` with no dependency cache

## 2. Dependency setup without a cache in '.github/workflows/e2e.yml'

**Saves about 38.5 min (~$0.86 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/e2e.yml`

Paste this:

```yaml
# in .github/workflows/e2e.yml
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
- uses: astral-sh/setup-uv@v5
  with:
    enable-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 248 executions of 3 setup/install step(s) took 55 min in total: actions/setup-node without `cache`; `npm install --legacy-peer-deps` with no dependency cache; astral-sh/setup-uv without `enable-cache`

## 3. Dependency setup without a cache in '.github/workflows/macos.yml'

**Saves about 38.5 min (~$0.86 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/macos.yml`

Paste this:

```yaml
# in .github/workflows/macos.yml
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
- uses: astral-sh/setup-uv@v5
  with:
    enable-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 248 executions of 3 setup/install step(s) took 55 min in total: actions/setup-node without `cache`; `npm install --legacy-peer-deps` with no dependency cache; astral-sh/setup-uv without `enable-cache`

## 4. Dependency setup without a cache in '.github/workflows/windows.yml'

**Saves about 38.5 min (~$0.86 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/windows.yml`

Paste this:

```yaml
# in .github/workflows/windows.yml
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
- uses: astral-sh/setup-uv@v5
  with:
    enable-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 248 executions of 3 setup/install step(s) took 55 min in total: actions/setup-node without `cache`; `npm install --legacy-peer-deps` with no dependency cache; astral-sh/setup-uv without `enable-cache`

## 5. Dependency setup without a cache in '.github/workflows/docs-build.yml'

**Saves about 10.5 min (~$0.09 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/docs-build.yml`

Paste this:

```yaml
# in .github/workflows/docs-build.yml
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
- uses: astral-sh/setup-uv@v5
  with:
    enable-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 202 executions of 3 setup/install step(s) took 15 min in total: actions/setup-node without `cache`; `npm install --no-package-lock --legacy-p` with no dependency cache; astral-sh/setup-uv without `enable-cache`

## 6. Dependency setup without a cache in '.github/workflows/docs.yml'

**Saves about 10.5 min (~$0.09 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/docs.yml`

Paste this:

```yaml
# in .github/workflows/docs.yml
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
- uses: astral-sh/setup-uv@v5
  with:
    enable-cache: true
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 203 executions of 4 setup/install step(s) took 15 min in total: actions/setup-node without `cache`; `npm install --no-package-lock --legacy-p` with no dependency cache; astral-sh/setup-uv without `enable-cache`; `uv pip install pytest` with no dependency cache

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
