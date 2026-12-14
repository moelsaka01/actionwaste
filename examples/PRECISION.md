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

---

# Round 2: precision of the fixed tool

## Method (written and committed before the sample was drawn)

**Population.** All findings in `examples/batch/*/report.json` (the 40-repo batch, regenerated after the round-1 fixes), minus the
25 findings already hand-checked in round 1 (matched on repo + detector + title). All 40 repos count, including the three kept out of the showcase.

**Seed and size.** Seed `20261216` (chosen before looking at any finding), sample size 40, `scripts/draw_sample2.py`. Findings are listed in a fixed order
(repos alphabetically, then report order) and drawn with Python's `random.Random(seed).sample`.

**Stratification.** By detector. Each detector gets 5 findings, or its whole pool if it has fewer. The remaining slots go one at a time, round-robin, to detectors
that still have findings, largest pool first, until the sample has 40. The allocation is a function of the pool sizes only.

**Hand-check.** Every sampled finding is checked against the raw run, job and step data and the workflow file as GitHub serves them (`scripts/inspect_finding.py`,
`scripts/wf.py` and `gh api`). The check is not blind (I see the tool's claim first). **Nothing is changed during the check**: no detector edits, no re-draws.
Bugs noticed are logged as "found after" for a later version. When I cannot establish that the waste is real from the data, I record the more conservative verdict.

**Verdicts.**
- **real**: the waste occurred as described, and applying the suggested change (after the review the report asks for) would be sound and would save the minutes claimed, within reason.
- **intentional**: the observation is true but the workflow does it on purpose, or the suggested change would break something the project relies on.
- **false positive**: the detector's claim is wrong (the described waste did not happen, the evidence was misread, or the suggested change cannot apply).

**Statistic.** Precision = real / sampled, per detector and overall, with a 95% Wilson score interval. A secondary figure, "observation correct", counts real + intentional.
The overall figure is reported both as the raw sample rate and re-weighted by how often each detector fires in the population (the sample is stratified, so the raw rate over-weights rare detectors).
Samples per detector are small, so the intervals are wide and are the honest result.

**Decision rule (set in advance).** A detector whose precision point estimate is under 60% gets its findings labelled "suggestion, review before applying" in reports,
or is turned off by default behind a flag. The decision and the reasoning are recorded with the results.


## Round 2 results

40 findings from the fixed batch (frame: 86 findings; seed `20261216`; allocation: duplicate 7, superseded 4, flaky 9, paths 8, missing cache 8, cache-never-read 4;
slow-step had no findings left in the frame, so it is unmeasured). All 40 were checked by hand and **no code was changed during the check**.

| Detector | Frame | Sampled | Real | Intentional | False positive | Precision (real) | 95% interval | Observation correct (real + intentional) |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| duplicate push + pull_request | 7 | 7 | 6 | 1 | 0 | **86%** | 49% to 97% | 100% |
| superseded runs | 4 | 4 | 4 | 0 | 0 | **100%** | 51% to 100% | 100% |
| flaky jobs | 28 | 9 | 7 | 1 | 1 | **78%** | 45% to 94% | 89% |
| paths filters (heuristic) | 17 | 8 | 5 | 0 | 3 | **62%** | 31% to 86% | 62% |
| missing dependency cache | 26 | 8 | 2 | 2 | 4 | **25%** | 7% to 59% | 50% |
| cache never read | 4 | 4 | 0 | 0 | 4 | **0%** | 0% to 49% | 0% |
| **all** | 86 | 40 | 24 | 4 | 12 | **60%** | 45% to 74% | 70% |

Overall precision is **60%** (24 of 40, interval 45% to 74%); re-weighted by how often each detector fires it is about **57%**.
For the detectors that stay on by default (duplicate, superseded, flaky, paths) the weighted figure is about **76%**.
Intervals are wide because each detector has only 4-9 samples. The low-precision detectors are clearly low (the best case for missing-cache is about 59%, for cache-never-read about 49%), the high ones
are reasonably high but could be anywhere in their interval.

### Decision (rule fixed before the check: under 60% means label or turn off)

- **Missing dependency cache (25%) and cache-never-read (0%): turned off by default**, behind `--include-experimental`. A 25% or 0% hit rate would put mostly wrong advice in every default report,
  and a label would not fix that. Reports say the checks were skipped, and when enabled their findings are labelled "suggestion, review before applying". These results held up across both rounds
  (round 1, before the fixes: 0 of 3 and 0 of 3).
- **Slow steps: shown, labelled "suggestion, review before applying".** It had 1 of 3 before the fixes and no findings left in this round's frame, so there is no post-fix number; the label stays until it is measured.
- **Paths filters (62.5%, interval 31% to 86%): kept on.** The point estimate clears the bar, but only just and with a wide interval; findings were already labelled HEURISTIC with a confidence level, and 3 of the 8 were false positives
  (workflows that validate or publish docs, or a merge-conflict labeler). Treat them as leads.
- **Duplicate, superseded, flaky: on, unlabelled.**

The batch reports in `examples/batch/` were generated before this default change (with every detector on), so they still contain the missing-cache and cache-never-read findings that round 2 sampled from.
A default run now omits them.

### Found after (bugs and weak spots seen during the check; not fixed, for a later version)

1. **Cache-never-read** reports caches that other actions manage: `node-cache-*` (written by `actions/setup-node`) and `codeql-trap-*` (CodeQL). Only `setup-*` and `buildkit*` were excluded. It also reports workflows that already use the
   suggested lockfile-hash key with `restore-keys` (sample 33). Write-once marker caches remain indistinguishable (round-1 sample 5).
2. **Missing cache** suggests `cache: npm` when the repo has no JS lockfile (it would fail), ignores explicit opt-outs (`enable-cache: false`, `package-manager-cache: false`), does not add `cache-dependency-path` for lockfiles in subfolders,
   always suggests `npm` for yarn projects, and flags a `setup-*` step because an install of **another ecosystem** exists in the workflow (a Ruby setup flagged by a Python `uv pip install`). The savings estimate then comes from the wrong step.
3. **Missing cache** cannot tell when uncached installs are the point of the test (RubyGems' own bundler tests).
4. **Flaky** attributes a failure to a downstream gate job (`needs:` aggregator) when the real flake is upstream, and suggests a retry wrapper on it (sample 9). Its retry advice for publish and release steps may be unsafe (sample 6).
5. **Paths** treats a workflow as docs-insensitive when its YAML does not mention `docs` or `.md`; it misses steps named "documentation", repos where the documentation is the product (a docs-site "Publish"), and workflows whose result depends on repo state
   (a merge-conflict labeler).
6. **Duplicate** flags cheap status-gate jobs that deliberately report on both events (sample 32).
7. **Superseded** minute estimates round up per job, so sub-minute overlaps are overstated (sample 38 claims 4 minutes for three one-minute jobs).
8. The 100-run window moves as repos run CI, so findings in a re-run differ at the edges.

### All 40 verdicts

| # | Detector | Repo | Verdict | Why |
|---|---|---|---|---|
| 1 | flaky | SpeciesFileGroup/taxonworks | real | failed (Login to DockerHub 25 min; Run image tests) then passed on a later attempt/scheduled run of the same commit; retry advice is sound |
| 2 | flaky | hpoenixf/open-etf-agent | real | attempt 1 failed in the release-archive build step, attempt 2 passed, same commit (1 min) |
| 3 | flaky | block/buzz-app | real | webkit shard failed in 'Functional journeys' on attempt 1, passed on attempt 2 |
| 4 | flaky | w0otdev/V-Notch | real | Windows shard 1/4 failed on attempts 1 and 2 and passed on attempt 3, same commit (~18 min wasted) |
| 5 | flaky | kingstacker/Libzora | real | 'Run quick portable tests' failed on attempt 1, passed on attempt 2, same commit |
| 6 | flaky | k4z3x0r/kazexor-patches | intentional | the waste is real (failed Release, passed on rerun) but the advice is a retry wrapper around a publish step, which could double-publish; log expired so root cause unknown |
| 7 | flaky | ruby/rubygems | real | jruby-on-Windows job failed in 'Install Dependencies' on attempt 2, passed on attempt 3 (transient install failure) |
| 8 | flaky | jqknono/coding-plans-for-copilot | real | 'Deploy to GitHub Pages' failed and a later workflow_run of the same commit passed (tiny) |
| 9 | flaky | ruby/rubygems | **false positive** | 'All rubygems jobs pass' is a gate job that fails only because an upstream job failed; the flake is the upstream job (sample 7), and a retry wrapper on the gate is meaningless |
| 10 | no-cache | avivsinai/agent-message-queue | real | setup-node without cache + `npm ci` at the repo root, which has package-lock.json; `cache: npm` applies (estimate generous) |
| 11 | no-cache | opengeos/anymap-ts | **false positive** | repo has no JS lockfile so `cache: npm` would error; uv cache is explicitly disabled (`enable-cache: false`) |
| 12 | no-cache | drevops/vortex | **false positive** | installs run yarn/composer in .vortex/tests; the pasted `cache: npm` would not cache them (needs yarn + cache-dependency-path), so the claimed savings do not follow |
| 13 | no-cache | Dicklesworthstone/frankenlibc | real | `cargo build --release` with no rust cache across 9 runs; Swatinem/rust-cache applies |
| 14 | no-cache | ruby/rubygems | intentional | RubyGems/Bundler's own realworld tests exercise `bundle install` and setup-ruby; caching Bundler would defeat what is being tested |
| 15 | no-cache | ruby/rubygems | **false positive** | setup-ruby was flagged only because `uv pip install` (a Python install) exists in the workflow, no Gemfile.lock at the root; the large estimate comes from that wrong association |
| 16 | no-cache | hpoenixf/open-etf-agent | intentional | setup-node has `package-manager-cache: false` set deliberately |
| 17 | no-cache | opengeos/anymap-ts | **false positive** | same as 11: no JS lockfile in the repo and uv cache explicitly disabled |
| 18 | paths | drevops/vortex | **false positive** | the workflow labels merge conflicts after any push; a docs-only push can create a conflict, so a paths filter would break it |
| 19 | paths | hpoenixf/open-etf-agent | **false positive** | the Verify workflow has a step 'Check reviewed six-layer documentation', so README changes do affect it |
| 20 | paths | fb0sh/dsh-pentester | real | workflow runs biome lint, typecheck and tests (pnpm); docs-only pushes cost 1 min each (tiny) |
| 21 | paths | Particular/docs.particular.net | **false positive** | the repo is the documentation site and 'Publish' publishes it; docs-only pushes are the point of the workflow |
| 22 | paths | Dicklesworthstone/frankenlibc | real | README-only push ran the CI workflow (2 min); nothing in the workflow refers to docs (low confidence, as labelled) |
| 23 | paths | efarsoft/DramaClip | real | docs/*.md and docs/**.xml pushes ran 10-13 min CI that has no docs step (one run also touched an image asset) |
| 24 | paths | openfga/cli | real | README.md and docs/*.md push ran an 8-min build/test; workflow does not reference docs |
| 25 | paths | SpeciesFileGroup/taxonworks | real | CHANGELOG.md, CLAUDE.md and ARCHITECTURE.md pushes ran 67-76 min builds |
| 26 | duplicate | zakura-core/zakura | real | the Lint jobs (MSRV, fast lints, rust checks...) ran for the same commit under push and pull_request |
| 27 | duplicate | w0otdev/V-Notch | real | full 25-min CI ran under push and pull_request for the same commit on `development` (the workflow listing `development` under push may be deliberate; the duplication still happened) |
| 28 | duplicate | k4z3x0r/kazexor-patches | real | Build/Test and gates ran under push and pull_request for the same dev commit |
| 29 | duplicate | lalalune/hyperliquid-source | real | the 200-280 min static-research job ran under both push and pull_request for the same commit; workflow is `on: [push, pull_request]` |
| 30 | duplicate | k4z3x0r/kazexor-patches | real | CodeQL Analyze (java-kotlin 7-9 min) ran under both triggers for the same commit |
| 31 | duplicate | zakura-core/zakura | real | Build crates (3 min) ran under both triggers for the same commit |
| 32 | duplicate | zakura-core/zakura | intentional | only the cheap status-gate jobs ran twice; the heavy jobs are already event-guarded in the workflow, and gating jobs report required statuses per event |
| 33 | cache-miss | kingstacker/Libzora | **false positive** | workflow already uses a lockfile-hash key with restore-keys, exactly the suggested fix; savings 1.3 min |
| 34 | cache-miss | Parcha-ai/agentrun | **false positive** | `node-cache-*` keys are written by actions/setup-node (pnpm store cache), not by a hand-written actions/cache step |
| 35 | cache-miss | Parcha-ai/agentrun | **false positive** | same as 34 |
| 36 | cache-miss | SpeciesFileGroup/taxonworks | **false positive** | `codeql-trap-*` is CodeQL's own cache, managed by github/codeql-action |
| 37 | superseded | EssentialsX/Essentials | real | a PR run was still running when a newer push to the same PR started; no concurrency group (1 min) |
| 38 | superseded | krystianokris/aura-domu | real | three PR runs started within a minute of each other, each superseding the previous; concurrency fix is sound (4 min claimed is generous for sub-minute jobs) |
| 39 | superseded | hpoenixf/open-etf-agent | real | consecutive pushes to one PR branch while the earlier 5-6 min Postgres run was still running |
| 40 | superseded | hpoenixf/open-etf-agent | real | consecutive pushes to one PR branch while earlier 8-job runs were still running |

## Fixed after round 2 (no new precision claim)

Three of the "found after" items touched detectors that are on by default, so they were fixed. Each has a regression test (`FixedAfterRound2` in `tests/test_actionwaste.py`;
five of the six tests fail on the old code, the sixth guards against over-fixing).

| # | Found-after item (round-2 sample) | Fix |
|---|---|---|
| 1 | Retry advice on publish, release and deploy steps (sample 6) | A flaky job whose name or failing step contains `publish`, `release` or `deploy` is reported as **"Flaky job '...': investigate"** with **no fix**. Its minutes still count as observed waste. |
| 2 | A gate job flagged as flaky because an upstream job failed (sample 9) | A failed job is skipped as a flaky candidate when a differently-named job in the same run attempt had already failed before it started. Matrix legs of the same job never count as upstream of each other, so a late-starting leg is not mistaken for a gate. |
| 3 | Superseded-run savings overstated for short jobs (sample 38) | Savings are now the real billed difference: the job's billed minutes minus what it would have billed if cancelled when the newer run started (rounded up per job, as GitHub does). Jobs saving under 1 minute are dropped, and a pair of runs with no job over that bar is not counted or listed as evidence. |

**These fixes have not been re-measured.** The 60% overall and about 76% default-on figures describe the tool *before* them; they are not a claim about the tool after them. The `examples/batch/` reports were also generated before them.

## v2 plans (not done for v1)

The two experimental detectors (off by default, `--include-experimental`) stay as they are for v1. Their found-after items, plus two default-on items that are not fixed yet, are the plan for v2. Any v2 release should re-measure on a fresh seeded sample.

**Missing dependency cache**
- Check that the repo actually has a lockfile before suggesting `cache: npm` (and the right manager, and `cache-dependency-path` for lockfiles in subfolders).
- Respect explicit opt-outs (`enable-cache: false`, `package-manager-cache: false`).
- Only flag a `setup-*` step when an install for the *same ecosystem* appears in the workflow, and base the savings on that install step.
- Allow for projects where uncached installs are the thing under test (for example a package manager's own test suite).

**Cache never read**
- Ignore cache families that other actions manage (`node-cache-*` from `actions/setup-node`, `codeql-trap-*` from CodeQL, and the `setup-*` and BuildKit prefixes already skipped).
- Skip workflows that already use a lockfile-hash key with `restore-keys`.
- Find a way to tell write-once marker caches from real misses.

**Default-on, not fixed yet**
- Paths filters: also treat repos whose product is documentation, steps named "documentation", and state-dependent workflows (such as merge-conflict labelers) as docs-sensitive.
- Duplicate runs: do not flag cheap status-gate jobs that report required checks on each event.

**Inherent:** the 100-run window moves as repos run CI, so a re-run differs at the edges.
