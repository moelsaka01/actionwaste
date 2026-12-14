# actionwaste report: drevops/vortex

Last 30 days, 100 completed runs analysed (1,192 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 3 min (~$0.02 est.), 0.3% of analysed minutes
- **Estimated further savings (assumption-based):** 495.1 min (~$3.17 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Duplicate push + pull_request runs in 'Label merge conflicts' | 3 | ~$0.02 | observed |
| 2 | Dependency setup without a cache in '.github/workflows/vortex-test-docs.yml' | 441.2 | ~$2.83 | estimated, confidence medium |
| 3 | Dependency setup without a cache in '.github/workflows/vortex-deploy-docs.yml' | 20.8 | ~$0.13 | estimated, confidence medium |
| 4 | Dependency setup without a cache in '.github/workflows/vortex-test-common.yml' | 15.5 | ~$0.10 | estimated, confidence medium |
| 5 | Dependency setup without a cache in '.github/workflows/vortex-test-installer.yml' | 15.5 | ~$0.10 | estimated, confidence medium |
| 6 | Dependency setup without a cache in '.github/workflows/vortex-test-windows.yml' | 1.1 | ~$0.01 | estimated, confidence medium |
| 7 | Runs on changes that can't affect 'Label merge conflicts' | 1 | ~$0.01 | estimated, HEURISTIC, confidence low |

## 1. Duplicate push + pull_request runs in 'Label merge conflicts'

**Saves about 3 min (~$0.02 est.)** over this window. Type: observed. Workflow: `.github/workflows/label-merge-conflict.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/label-merge-conflict.yml
on:
  push:
    branches: [main]
  pull_request:
```

3 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit 805d833 on 'feature/3391-deploy-on-label': Label merge conflicts ran in push run #49224300341 and again in pull_request run #49224307116
- commit 4ea8591 on 'feature/3455-pin-binary-checksums': Label merge conflicts ran in push run #49216551358 and again in pull_request run #49216559800
- commit 621fba4 on 'feature/3457-lagoon-trusted-hosts': Label merge conflicts ran in push run #49215322648 and again in pull_request run #49215330159

## 2. Dependency setup without a cache in '.github/workflows/vortex-test-docs.yml'

**Saves about 441.2 min (~$2.83 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/vortex-test-docs.yml`

Paste this:

```yaml
# in .github/workflows/vortex-test-docs.yml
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
- 339 executions of 7 setup/install step(s) took 630 min in total: actions/setup-node without `cache`; `yarn run update-variables` with no dependency cache; `yarn install --frozen-lockfile` with no dependency cache; `yarn run lint` with no dependency cache; `yarn run test:coverage` with no dependency cache; `yarn run spellcheck` with no dependency cache; `yarn run lint-prose` with no dependency cache

## 3. Dependency setup without a cache in '.github/workflows/vortex-deploy-docs.yml'

**Saves about 20.8 min (~$0.13 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/vortex-deploy-docs.yml`

Paste this:

```yaml
# in .github/workflows/vortex-deploy-docs.yml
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
- 189 executions of 3 setup/install step(s) took 30 min in total: actions/setup-node without `cache`; `yarn install --frozen-lockfile` with no dependency cache; `yarn run update-variables` with no dependency cache

## 4. Dependency setup without a cache in '.github/workflows/vortex-test-common.yml'

**Saves about 15.5 min (~$0.10 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/vortex-test-common.yml`

Paste this:

```yaml
# in .github/workflows/vortex-test-common.yml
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
- 181 executions of 2 setup/install step(s) took 22 min in total: actions/setup-node without `cache`; `yarn install --frozen-lockfile` with no dependency cache; `composer install` with no dependency cache

## 5. Dependency setup without a cache in '.github/workflows/vortex-test-installer.yml'

**Saves about 15.5 min (~$0.10 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/vortex-test-installer.yml`

Paste this:

```yaml
# in .github/workflows/vortex-test-installer.yml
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
- 181 executions of 2 setup/install step(s) took 22 min in total: actions/setup-node without `cache`; `composer install` with no dependency cache

## 6. Dependency setup without a cache in '.github/workflows/vortex-test-windows.yml'

**Saves about 1.1 min (~$0.01 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/vortex-test-windows.yml`

Paste this:

```yaml
# in .github/workflows/vortex-test-windows.yml
- uses: actions/cache@v4
  with:
    path: <package cache dir, e.g. ~/.npm or ~/.cache/pip>
    key: ${{ runner.os }}-deps-${{ hashFiles('**/<lockfile>') }}
    restore-keys: |
      ${{ runner.os }}-deps-
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 7 executions of 1 setup/install step(s) took 2 min in total: `composer install` with no dependency cache

## 7. Runs on changes that can't affect 'Label merge conflicts'

**Saves about 1 min (~$0.01 est.)** over this window. Type: estimated, HEURISTIC, confidence low. Workflow: `.github/workflows/label-merge-conflict.yml`

> **Heuristic finding, confidence low.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/label-merge-conflict.yml
on:
  push:
    paths-ignore:
      - '**.mdx'
  pull_request:
    paths-ignore:
      - '**.mdx'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 1 of 9 runs with known changed files touched only docs/media files, e.g. .vortex/docs/content/development/variables.mdx

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
