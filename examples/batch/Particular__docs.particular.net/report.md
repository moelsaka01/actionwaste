# actionwaste report: Particular/docs.particular.net

Last 30 days, 100 completed runs analysed (271 billable minutes). Generated 2026-12-14.

> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same usage would cost on a private repository.

> All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners (each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.
> Rates source: live from https://docs.github.com/en/billing/reference/actions-runner-pricing (cached today).

## What you can save

- **Observed waste:** 1 min (~$0.01 est.), 0.4% of analysed minutes
- **Estimated further savings (assumption-based):** 83.1 min (~$0.59 est.)

| # | Fix | Saves (min) | Est. cost | Type |
|---|---|---:|---:|---|
| 1 | Duplicate push + pull_request runs in 'Copilot Setup Steps' | 1 | ~$0.01 | observed |
| 2 | Runs on changes that can't affect 'PullRequest' | 53 | ~$0.41 | estimated, HEURISTIC, confidence high |
| 3 | Runs on changes that can't affect 'VerifyMaster' | 16 | ~$0.10 | estimated, HEURISTIC, confidence high |
| 4 | Runs on changes that can't affect 'Publish' | 14 | ~$0.08 | estimated, HEURISTIC, confidence high |
| 5 | Dependency setup without a cache in '.github/workflows/run-scripts.yml' | 0.1 | ~$0.00 | estimated, confidence medium |

## 1. Duplicate push + pull_request runs in 'Copilot Setup Steps'

**Saves about 1 min (~$0.01 est.)** over this window. Type: observed. Workflow: `.github/workflows/copilot-setup-steps.yml`

Paste this:

```yaml
# replace the `on:` block in .github/workflows/copilot-setup-steps.yml
on:
  push:
    branches: [master]
  pull_request:
```

1 commits ran the same jobs twice, once for the branch push and once for its pull request. Limit `push` to the default branch so branch pushes are built only through their PR. Check first that nothing relies on branch-push runs (for example branches without PRs).

Evidence:
- commit 210382d on 'renovate/particular.docstool-7.x': Copilot setup ran in push run #49217032254 and again in pull_request run #49217043569

## 2. Runs on changes that can't affect 'PullRequest'

**Saves about 53 min (~$0.41 est.)** over this window. Type: estimated, HEURISTIC, confidence high. Workflow: `.github/workflows/validate-pull-requests.yml`

> **Heuristic finding, confidence high.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/validate-pull-requests.yml
on:
  push:
    paths-ignore:
      - '**.md'
      - '**.png'
      - '**.txt'
  pull_request:
    paths-ignore:
      - '**.md'
      - '**.png'
      - '**.txt'
```

HEURISTIC. These runs changed only documentation/media files. Review before applying: if this workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` filter will leave the check pending on docs-only PRs.

Evidence:
- 15 of 20 runs with known changed files touched only docs/media files, e.g. Snippets/Templates/Templates_6/usage.txt, Snippets/Templates/Templates_7/usage.txt, monitoring/metrics/definitions.md, monitoring/metrics/queue-length-troubleshooting.md

## 3. Runs on changes that can't affect 'VerifyMaster'

**Saves about 16 min (~$0.10 est.)** over this window. Type: estimated, HEURISTIC, confidence high. Workflow: `.github/workflows/validate-master.yml`

> **Heuristic finding, confidence high.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/validate-master.yml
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
- 8 of 10 runs with known changed files touched only docs/media files, e.g. .github/skills/particular-docs-review/SKILL.md, README.md, transports/google-pub-sub/topology.md, transports/google-pub-sub/transaction-support.md

## 4. Runs on changes that can't affect 'Publish'

**Saves about 14 min (~$0.08 est.)** over this window. Type: estimated, HEURISTIC, confidence high. Workflow: `.github/workflows/publish-samples.yml`

> **Heuristic finding, confidence high.** Review before applying.

Paste this:

```yaml
# add under the push / pull_request triggers in .github/workflows/publish-samples.yml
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
- 8 of 10 runs with known changed files touched only docs/media files, e.g. .github/skills/particular-docs-review/SKILL.md, README.md, transports/google-pub-sub/topology.md, transports/google-pub-sub/transaction-support.md

## 5. Dependency setup without a cache in '.github/workflows/run-scripts.yml'

**Saves about 0.1 min (~$0.00 est.)** over this window. Type: estimated, confidence medium. Workflow: `.github/workflows/run-scripts.yml`

Paste this:

```yaml
# in .github/workflows/run-scripts.yml
- uses: actions/setup-dotnet@<keep>
  with:
    cache: true   # dotnet
- uses: actions/setup-node@v4
  with:
    node-version: <keep your version>
    cache: npm   # or yarn / pnpm
```

Estimate: a warm cache typically removes about 70% of dependency-install time (an assumption, not a measurement). Add the cache option shown below to the matching step.

Evidence:
- 1 executions of 2 setup/install step(s) took 0 min in total: actions/setup-dotnet without `cache`; actions/setup-node without `cache`

---
Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.
