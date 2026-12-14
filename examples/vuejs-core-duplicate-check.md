# Hand check: vuejs/core "duplicate push + pull_request runs"

**Verdict: the original finding was a false positive from actionwaste, not real waste. The detector was fixed.**

The first version reported 198 minutes and suggested limiting `push` to `main`. By hand, for commit `93da09d` on a `renovate/lint` branch:

| Run | Jobs that ran |
|---|---|
| push #49105328066 | `continuous-release`, and `test` (unit, windows unit, e2e, lint) |
| pull_request #49105332614 | `continuous-release`; `test` was **skipped** |

`ci.yml` already guards the test job: `if: github.event_name == 'push' || <PR comes from a fork>`. So tests for same-repo branches run exactly once, on the push run, **on purpose**. The tool had billed the push run's full test minutes as waste, and its suggested fix would have stopped tests running for in-repo PR branches. That would have made things worse.

What really overlaps is the `continuous-release` job (it publishes preview packages with `pkg-pr-new`), which runs under both triggers: about 24 minutes over 30 days (24 commits, about 1 min each). That is probably deliberate too (the PR-triggered run is what links a preview to its PR), so treat it as low value.

**Fix in actionwaste:** the duplicate detector now compares per job, counts only jobs that actually executed in both runs (skipped jobs cost nothing), takes the cheaper copy as the waste, and only suggests limiting `push` when every job in the push run is duplicated. Otherwise it suggests an `if:` on just the duplicated jobs, with medium confidence and a note that it may be intentional. Regression tests were added.

Result for vuejs/core now: 26 observed minutes (after the later fixes too), down from 201.
