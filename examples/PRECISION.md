# Precision check: 25 hand-verified findings

Method: from the 134 findings in the first 40-repo batch, I drew 25 at random with a fixed seed (`20261214`,
`scripts/draw_sample.py`), stratified by detector with the allocation fixed in advance (slow-step 3, cache-miss 3, superseded 4,
duplicate 4, paths 4, flaky 4, no-cache 3). Each was checked by hand against the raw run, job and step data and the workflow file
(`scripts/inspect_finding.py`, `scripts/wf.py`). Verdicts:

- **real**: the waste happened as described and the suggested fix is sound
- **intentional**: the observation is correct but the workflow does it on purpose, so the advice would be wrong
- **false positive**: the detector was wrong

Nothing was retuned to the sample: no thresholds changed. Only logic bugs were fixed, each with a regression test that fails on the old code.

## Precision per detector (before the fixes)

| Detector | Sampled | Real | Intentional | False positive | Precision (real / sampled) |
|---|---:|---:|---:|---:|---:|
| duplicate push + pull_request | 4 | 3 | 1 | 0 | 75% |
| superseded runs | 4 | 2 | 0 | 2 | 50% |
| paths filters (heuristic) | 4 | 2 | 0 | 2 | 50% |
| flaky jobs | 4 | 2 | 1 | 1 | 50% |
| slow steps | 3 | 1 | 0 | 2 | 33% |
| cache misses | 3 | 0 | 1 | 2 | 0% |
| missing cache | 3 | 0 | 0 | 3 | 0% |
| **All 25** | **25** | **10** | **3** | **12** | **40%** |

Weighted by how often each detector fires (the 134 findings), the expected overall precision before the fixes was about 33%.
Each cell has only 3-4 samples, so every per-detector figure has a very wide margin of error (a 4-sample cell cannot distinguish 50% from 20% or 80%).
Read the table as "where the bugs were", not as stable rates.

## What the check found (all fixed, each with a regression test)

1. **Never-started jobs were billed.** A job that never got a runner (empty `runner_name`, no steps) waited 24 h and was auto-cancelled, and was counted as 1,440 billable minutes. This inflated minutes and waste, notably for one repo (billable minutes fell from 81,368 to 11,329 on re-run). A run that never really ran also could not have "superseded" anything.
2. **Default-branch pushes slipped past the exclusion.** Pushes to the default branch list unrelated PR numbers, so runs were grouped by PR number and not by branch.
3. **Matrix legs counted as flaky.** One failing and one passing leg of the same attempt are not a retry. Flaky now requires an exact job name and a later attempt or run that passed.
4. **`.txt` treated as documentation.** Test data and program inputs were being called docs.
5. **Docker cache advice on non-build steps.** A `test:docker` script and a plain `docker build` with its own cache were flagged. Now only `docker/build-push-action` steps get `cache-from` advice.
6. **Dependency-cache advice with nothing to cache.** Global installs (`npm install -g`) and `setup-*` actions in workflows that install no dependencies were flagged.
7. **BuildKit's own cache blobs** were reported as keys that never hit.

## After the fixes

I re-ran the whole batch. Of the 25 sampled findings: **all 12 false positives are gone, 9 of the 10 real ones are still reported**
(the tenth, sample 12, dropped out because the 100-run window moved past its runs) and all 3 intentional ones remain
(the tool cannot know intent from run data; the report tells you to check).

This is **not** a post-fix precision measurement: I fixed bugs found in this very sample, so it would be biased. A fresh seeded sample
is needed to measure the fixed tool, and I have not done that yet.

Known remaining weak spots: write-once "marker" caches (sample 5) still look like cache misses; workflows that deliberately
run under both triggers (sample 14) are still reported (the explanation says to check); the `paths` heuristic can't see intent.

## All 25 verdicts (before the fixes)

| # | Detector | Repo | Verdict | Why | Still reported after fixes |
|---|---|---|---|---|---|
| 1 | slow-step | Parcha-ai/agentrun | **false positive** | step is `pnpm ... run test:docker` (a test script); docker rule matched the name, cache-from does not apply | no |
| 2 | slow-step | SpeciesFileGroup/taxonworks | **false positive** | uses `docker build` plus actions/cache + docker load already; build-push-action advice inapplicable | no |
| 3 | slow-step | haileyok/cocoon | real | docker/build-push-action with no cache-from/cache-to; 68 runs, ~1.7 min each | yes |
| 4 | cache-miss | AixleHQ/flow | **false positive** | BuildKit-managed cache blobs (content-addressed), nothing to paste | no |
| 5 | cache-miss | w0otdev/V-Notch | intentional | deliberate write-once 'validation succeeded for this content hash' marker cache, read only if identical content reruns | yes |
| 6 | cache-miss | synnaxlabs/synnax | **false positive** | BuildKit-managed cache blobs | no |
| 7 | superseded | frostwire/frostwire | **false positive** | all runs are pushes to the default branch (master); pull_requests field carried unrelated PR numbers so the default-branch exclusion was bypassed | no |
| 8 | superseded | errhythm/ccswap | real | pull_request run A still running when a push to the same PR branch started run B; both full runs | yes |
| 9 | superseded | lalalune/hyperliquid-source | real | consecutive pushes to branch codex/node115-action-wire while a 3h job was running; no concurrency group (savings inflated by never-started jobs, fixed) | yes |
| 10 | superseded | frostwire/frostwire | **false positive** | same default-branch exclusion bug as 7 | no |
| 11 | duplicate | Particular/docs.particular.net | real | same 1-min job ran under push and pull_request for the same commit (tiny) | yes |
| 12 | duplicate | zakura-core/zakura | real | 7-min Docker config test ran under both push (release/**) and pull_request for the same commit | no |
| 13 | duplicate | zakura-core/zakura | real | changelog check ran under push and pull_request for the same commit (tiny) | yes |
| 14 | duplicate | drevops/vortex | intentional | workflow comment says push and pull_request runs deliberately check different sets of PRs | yes |
| 15 | paths | Parcha-ai/agentrun | real | 9-min main check on a push that changed only .md files; workflow never references docs | yes |
| 16 | paths | zakura-core/zakura | **false positive** | test-checkpoints.txt is test data, and the workflow checks changelog fragments on every change; .txt was treated as docs | no |
| 17 | paths | zakura-core/zakura | **false positive** | same .txt test data file; the e2e test consumes it | no |
| 18 | paths | EssentialsX/Essentials | real | README.md-only push triggered a full build-and-upload job; workflow has no paths filter | yes |
| 19 | flaky | otwcode/otwarchive | real | attempt 1 failed in 'apt-get update' (transient), attempt 2 passed on the same commit | yes |
| 20 | flaky | hpoenixf/open-etf-agent | intentional | step 'Verify owner merge and publish once' is a gate that passes when rerun after the merge; a retry wrapper would be wrong | yes |
| 21 | flaky | VoX/lod-server-support | real | gametests failed in attempt 1 and passed in attempt 2 for the same commit | yes |
| 22 | flaky | Dicklesworthstone/frankenlibc | **false positive** | failing and passing 'execute' jobs were matrix legs of the same attempt, not a retry | no |
| 23 | no-cache | avivsinai/agent-message-queue | **false positive** | setup-node plus a global CLI install (`npm install --global`); no lockfile, cache: npm would error | no |
| 24 | no-cache | Parcha-ai/agentrun | **false positive** | setup-node only runs a script; nothing is installed so a cache saves nothing | no |
| 25 | no-cache | avivsinai/agent-message-queue | **false positive** | global `npm install -g` flagged; setup-go v7 already caches by default | no |
