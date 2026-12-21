# actionwaste

**Find the GitHub Actions minutes your CI wastes, and get the YAML to fix each one. Free, local, built on the `gh` CLI.**

![A real actionwaste run on vuejs/core: summary, one finding, and the YAML fix](docs/demo.gif)

*A real run (20 seconds) on a well-run open-source project. [Static screenshot](docs/demo.png).*

## Quick start

You need Python 3.11+ and the [GitHub CLI](https://cli.github.com/), logged in once with `gh auth login`.

```powershell
git clone https://github.com/moelsaka01/actionwaste
cd actionwaste
python -m actionwaste owner/repo --days 30
```

Add `--out reports/` for a Markdown report and JSON, or `--json` for JSON on stdout. All GitHub access goes through `gh api` with read-only requests, so it uses your existing login.
actionwaste never reads, prints or stores your token, and it never writes to a repository.

## How much can you trust it?

I hand-checked my own tool's findings against the raw run data, in seeded, stratified samples, and fixed what I found.
Here is the measured precision of the checks that run by default (second sample: 40 findings, 95% Wilson intervals):

| Check | Real / sampled | Precision | 95% interval |
|---|---:|---:|---|
| Superseded runs (`concurrency` fix) | 4 / 4 | 100% | 51% to 100% |
| Duplicate push + pull_request runs | 6 / 7 | 86% | 49% to 97% |
| Flaky jobs (failed, then passed on the same commit) | 7 / 9 | 78% | 45% to 94% |
| Paths filters (heuristic) | 5 / 8 | 62% | 31% to 86% |

Weighted by how often each check fires, that is about **76%** for the default-on checks. Overall, across all checks including the two that are now opt-in, the tool went from
**40%** (first sample, before fixes) to **60%** (second sample, after seven bug fixes). The two weakest checks (missing dependency cache, 25%; cache never read, 0%) are
**off by default** behind `--include-experimental`.

Read these numbers with care: each row has only 4 to 9 samples, so the intervals are wide; "real" means the waste happened and the suggested fix is sound; and three
fixes were made *after* this measurement and have not been re-measured. Method, definitions, all 65 verdicts and the bugs I found: [examples/PRECISION.md](examples/PRECISION.md).

**What it will not do:** make a big claim about savings. On 40 public repos the median waste was **0.19%** of billable minutes. Most pipelines are fine; this is for finding the few things that are not.

## Known limits

Two checks that run by default have known weak spots (found in my own hand check, [examples/PRECISION.md](examples/PRECISION.md)). Treat their findings as leads to read, not changes to apply blindly.

- **Docs-only path changes (`paths` finding).** The check guesses that a workflow does not need to run for changes to docs, images or similar files. It can be wrong when the documentation *is* the product (a docs-site build or publish), when a step validates documentation under a name the check does not recognise, or when a workflow depends on repository state (for example a merge-conflict labeler). It is labelled heuristic with a confidence level, and 3 of 8 sampled findings were false positives.
- **Duplicate status-gate jobs (`duplicate` finding).** Cheap "gate" or aggregator jobs that report a required check on both `push` and `pull_request` are sometimes deliberate, but can be flagged as duplicates. The finding says when it may be intentional; check whether a branch-protection rule needs the job on both events before limiting a trigger.

Also: it only sees the most recent runs (100 by default), so results shift at the edges between runs, and costs are estimates.

## Where this helps

actionwaste pays off on **private repositories with billed minutes**. Public repositories run free on standard hosted runners, so for them
the dollar figures are only "what this would cost privately". Where billing is real, the places to run it are:

- private repos on a paid plan that exhaust their included minutes, or any repo using larger runners (billed even when public), macOS or Windows runners
- teams with many branches and PRs (superseded and duplicate runs scale with push frequency)
- long-running jobs, where one forgotten `concurrency` block can cancel hours of duplicated work

Self-hosted runner minutes are not billed by GitHub, but the same waste still costs you machine time and queueing.

On 40 public repos I found waste in 25, but a median of only 0.19% of minutes: most pipelines are not wasteful, and the value is in the few that are
(see `examples/README.md`). Treat every finding as a lead to check, not a verdict. Measured precision (hand-checked, seeded samples; `examples/PRECISION.md`):
60% overall after the first round of fixes (24 of 40; 95% interval 45% to 74%), about 76% for the checks that run by default.

## What it finds

Every finding states the minutes it would have saved and gives YAML you can paste.

| Finding | Type | Fix it suggests |
|---|---|---|
| **Superseded runs**: a run kept going after a newer push to the same branch/PR started the same workflow | observed | `concurrency` group with `cancel-in-progress` (default-branch pushes are excluded from the savings) |
| **Flaky jobs**: failed, then passed for the same commit (rerun or re-triggered) | observed | retry wrapper on the failing step, as a stop-gap |
| **Duplicate runs**: the same jobs really ran for the same commit under both `push` and `pull_request` (skipped jobs don't count) | observed | limit `push` to the default branch, or an `if:` on just the duplicated jobs; the report says when it may be deliberate |
| **Runs on changes that can't affect them** | **heuristic**, with a confidence level | `paths-ignore` filters |
| **Setup steps with no cache** (off by default; `--include-experimental`) | estimated | `cache:` option / `actions/cache` snippet |
| **Caches that keep missing** (written, never read back; off by default; `--include-experimental`) | estimated, low confidence | key from the lockfile + `restore-keys` |
| **Very slow steps** (labelled "suggestion"; Docker builds without layer cache, full checkouts; steps with no minute-reducing fix, such as plain test steps, are deliberately not listed) | estimated, low confidence | `cache-from: type=gha` / shallow checkout |

"Observed" means the minutes come straight from recorded runs. "Estimated" rests on an assumption that the report states (for example, a warm cache removes about 70% of install time).

### How findings are ranked

Findings are ranked by **estimated cost**, highest first, using GitHub's per-minute rate for each runner type, so 30 wasted macOS minutes (about $1.86) rank above 100 wasted Linux minutes (about $0.60). Observed findings still come before estimated ones. Self-hosted runners cost $0, but their minutes still burn time and queue capacity, so those findings are listed after the billed ones, ranked by minutes, and labelled "self-hosted (not billed)". On a public repository, where standard runners are free, ranking uses the cost the same usage would have on a private repository.

Each finding shows its runner type (Linux, Windows, macOS or self-hosted), with a per-type breakdown when it spans several (for example "macOS 30 min, Linux 12 min"); the JSON has the same under `runner_os` and `runner_breakdown`. `--sort minutes` restores ranking by minutes.

### The `paths` finding is a heuristic

It flags workflows that ran on commits or PRs which only touched docs or media files, and have no `paths` filter. It cannot know whether a required status check depends on that workflow, or whether the workflow builds or lints docs. Confidence is **high** (5 or more matching runs, workflow doesn't mention docs), **medium** (2-4), or **low** (1 run, or the workflow mentions docs). Review before applying. It only examines up to `--max-commit-lookups` runs, so its savings are a lower bound.

## Install and run

```powershell
git clone https://github.com/moelsaka01/actionwaste
cd actionwaste
python -m actionwaste owner/repo --days 30
# or: pip install -e .   then   actionwaste owner/repo
```

Options:

| Flag | Meaning |
|---|---|
| `--days N` | look-back window (default 30) |
| `--max-runs N` | cap on completed runs analysed (default 300) |
| `--max-commit-lookups N` | cap on commit/PR file lookups used by the `paths` check (default 120) |
| `--sort cost\|minutes` | rank findings by estimated cost (default) or by minutes saved |
| `--include-experimental` | also run the checks whose measured precision is under 60% (missing dependency cache, cache never read); their findings are labelled "suggestion, review before applying" |
| `--json` | print the full report as JSON |
| `--out DIR` | write `report.md` and `report.json` into `DIR` |
| `--no-cache` / `--cache-dir DIR` | control the on-disk API cache |
| `--offline-pricing` | use the pinned rate table instead of fetching GitHub's pricing page |

Exit code 0 on success, 1 on API errors, 2 on bad arguments.

## Costs are estimates

At run time actionwaste reads per-minute hosted-runner rates from GitHub's published
[runner pricing page](https://docs.github.com/en/billing/reference/actions-runner-pricing).
If the page can't be fetched or parsed it falls back to a pinned table and says so in the report.
Every dollar figure is labelled an estimate: each job is rounded up to whole minutes, runner type is inferred from
job labels (larger runners with custom labels are priced as standard Linux), self-hosted jobs are priced at $0,
and **public repositories run free on standard runners**, so for them the cost is "what it would cost on a private repo".

## How it works and its limits

- Pulls completed runs (up to `--max-runs`) and their jobs/steps, the workflow file at the latest commit, the cache list,
  and (for the `paths` check) changed files per commit/PR, all through `gh api`.
- Responses are cached on disk (`%LOCALAPPDATA%\actionwaste\cache` on Windows). Completed-run data is immutable, so reruns are fast.
- Rate limits: it checks the quota, waits for the reset when that is under 15 minutes, and otherwise stops and reports a
  partial result with a warning rather than failing.
- Workflow YAML is inspected with simple line-based scanning (no YAML dependency), so unusual formatting can hide a
  step from the cache check. It errs on the side of not suggesting something.
- Job and log data for old runs can expire on GitHub, and `--max-runs` bounds how much history is read.
- It never opens issues or PRs and never writes to a repo. All calls are read-only `GET`s.

## Examples

`examples/` holds reports from 48 public repos, plus `examples/README.md` with aggregate results and `examples/PRECISION.md` with the hand-checked precision sample. They are snapshots, not rankings,
and not endorsements or criticism of those projects.

## Tests

```powershell
python -m unittest discover -s tests
```

Tests never touch the network: `tests/fixtures/cli_cli.json` holds responses recorded from a public repo
(`python tests/record.py owner/repo out.json` records a new one), and the detectors are also tested with synthetic runs.

## License

MIT
