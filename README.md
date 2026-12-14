# actionwaste

Find wasted GitHub Actions minutes in a repo's CI history, and get a **ready-to-paste YAML fix** for each one.

```
actionwaste owner/repo --days 30
```

It is free, runs locally, and has no dependencies beyond Python 3.11+ and the [GitHub CLI](https://cli.github.com/) (`gh`). All GitHub access goes through `gh api`, so it uses your existing `gh auth login`. actionwaste never reads, prints, or stores your token.

## Where this helps

actionwaste pays off on **private repositories with billed minutes**. Public repositories run free on standard hosted runners, so for them
the dollar figures are only "what this would cost privately". Where billing is real, the places to run it are:

- private repos on a paid plan that exhaust their included minutes, or any repo using larger runners (billed even when public), macOS or Windows runners
- teams with many branches and PRs (superseded and duplicate runs scale with push frequency)
- long-running jobs, where one forgotten `concurrency` block can cancel hours of duplicated work

Self-hosted runner minutes are not billed by GitHub, but the same waste still costs you machine time and queueing.

On 40 public repos we found waste in 25, but a median of only 0.19% of minutes: most pipelines are not wasteful, and the value is in the few that are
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
