import json
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fakeapi import ReplayApi
from actionwaste import detectors as D, yamlscan as Y
from actionwaste.cli import main
from actionwaste.collect import Context, Data, Job, Run, Step, collect
from actionwaste.ghapi import GhApi, RateLimited
from actionwaste.pricing import FALLBACK_RATES, Pricing, load_pricing, parse_pricing_html, sku_for_labels
from actionwaste.report import to_json, to_markdown, totals

T0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
CI = ".github/workflows/ci.yml"
_id = [1000]


def nid():
    _id[0] += 1
    return _id[0]


def job(run_id, start_min, dur_min, name="test", concl="success", attempt=1, steps=None, labels=("ubuntu-latest",)):
    s = T0 + timedelta(minutes=start_min)
    return Job(nid(), run_id, attempt, name, concl, s, s + timedelta(minutes=dur_min), list(labels), steps or [])


def run(start_min, dur_min, event="push", branch="feat", sha=None, pr=None, concl="success", path=CI, jobs=None, attempt=1):
    rid = nid()
    r = Run(rid, 1, "CI", path, event, branch, sha or f"{rid:040x}", attempt,
            T0 + timedelta(minutes=start_min), T0 + timedelta(minutes=start_min + dur_min), concl, pr)
    r.jobs = jobs if jobs is not None else [job(rid, start_min, dur_min)]
    return r


class FakeCtx(Context):
    def __init__(self, data, texts=None, files=None):
        self.data, self._texts, self._f = data, texts or {}, files or {}

    def workflow_text(self, path):
        return self._texts.get(path)

    def changed_files(self, r):
        return self._f.get(r.id)


class Detectors(unittest.TestCase):
    def test_superseded_flags_overlapping_runs_and_gives_concurrency_yaml(self):
        a = run(0, 10, sha="a" * 40)          # still running when b starts at minute 3
        b = run(3, 10, sha="b" * 40)
        data = Data("o/r", 30, runs=[a, b])
        fs = D.superseded_runs(data, FakeCtx(data, {CI: "on: push\njobs: {}"}))
        self.assertEqual(len(fs), 1)
        f = fs[0]
        self.assertEqual(f.minutes, 7)  # minutes 3..10 would have been cancelled
        self.assertIn("cancel-in-progress", f.fix_yaml)
        self.assertIn("concurrency:", f.fix_yaml)

    def test_superseded_ignored_when_default_branch_or_already_cancelling(self):
        main_runs = [run(0, 10, branch="main"), run(3, 10, branch="main")]
        data = Data("o/r", 30, default_branch="main", runs=main_runs)
        self.assertEqual(D.superseded_runs(data, FakeCtx(data)), [])
        runs = [run(0, 10), run(3, 10)]
        data = Data("o/r", 30, runs=runs)
        txt = "concurrency:\n  group: x\n  cancel-in-progress: true\n"
        self.assertEqual(D.superseded_runs(data, FakeCtx(data, {CI: txt})), [])

    def test_sequential_runs_are_not_superseded(self):
        data = Data("o/r", 30, runs=[run(0, 5), run(10, 5)])
        self.assertEqual(D.superseded_runs(data, FakeCtx(data)), [])

    def test_flaky_failed_then_passed_same_commit(self):
        sha = "c" * 40
        fail_step = Step("Run tests", "failure", T0, T0 + timedelta(minutes=4))
        r1 = run(0, 5, sha=sha, concl="failure", jobs=[])
        r1.jobs = [job(r1.id, 0, 5, concl="failure", steps=[fail_step])]
        r2 = run(10, 5, sha=sha)
        data = Data("o/r", 30, runs=[r1, r2])
        fs = D.flaky_jobs(data, FakeCtx(data))
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0].minutes, 5)
        self.assertIn("Run tests", fs[0].fix_yaml)
        self.assertIn("retry", fs[0].fix_yaml)

    def test_real_failure_that_never_passes_is_not_flaky(self):
        r1 = run(0, 5, sha="d" * 40, concl="failure", jobs=[])
        r1.jobs = [job(r1.id, 0, 5, concl="failure")]
        data = Data("o/r", 30, runs=[r1])
        self.assertEqual(D.flaky_jobs(data, FakeCtx(data)), [])

    def test_flaky_via_rerun_attempts_in_one_run(self):
        r = run(0, 12, sha="e" * 40, jobs=[])
        r.jobs = [job(r.id, 0, 4, concl="failure", attempt=1), job(r.id, 6, 4, attempt=2)]
        data = Data("o/r", 30, runs=[r])
        fs = D.flaky_jobs(data, FakeCtx(data))
        self.assertEqual(fs[0].minutes, 4)

    def test_duplicate_push_and_pull_request(self):
        sha = "f" * 40
        data = Data("o/r", 30, runs=[run(0, 6, event="push", branch="feat", sha=sha),
                                     run(0, 6, event="pull_request", branch="feat", sha=sha, pr=9)])
        fs = D.duplicate_triggers(data, FakeCtx(data))
        self.assertEqual(fs[0].minutes, 6)
        self.assertIn("branches: [main]", fs[0].fix_yaml)

    def test_duplicate_ignores_skipped_pr_jobs_and_does_not_suggest_dropping_push(self):
        # vuejs/core shape: PR run skips the heavy `test` job; only `release` runs in both
        sha = "7" * 40
        push = run(0, 6, event="push", branch="feat", sha=sha, jobs=[])
        push.jobs = [job(push.id, 0, 5, name="test"), job(push.id, 0, 1, name="release")]
        pr = run(0, 2, event="pull_request", branch="feat", sha=sha, pr=3, jobs=[])
        pr.jobs = [job(pr.id, 0, 0, name="test", concl="skipped"), job(pr.id, 0, 1, name="release")]
        data = Data("o/r", 30, runs=[push, pr])
        fs = D.duplicate_triggers(data, FakeCtx(data, {CI: "on: [push, pull_request]\njobs:\n  test:\n    if: github.event_name == 'push'\n"}))
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0].minutes, 1)           # only the duplicated release job, not the 5 min of tests
        self.assertNotIn("branches: [main]", fs[0].fix_yaml)
        self.assertIn("if:", fs[0].fix_yaml)
        self.assertEqual(fs[0].confidence, "medium")

    def test_no_duplicate_when_pr_run_only_skips(self):
        sha = "8" * 40
        push = run(0, 5, event="push", branch="feat", sha=sha)
        pr = run(0, 0, event="pull_request", branch="feat", sha=sha, pr=3, jobs=[])
        pr.jobs = [job(pr.id, 0, 0, concl="skipped")]
        data = Data("o/r", 30, runs=[push, pr])
        self.assertEqual(D.duplicate_triggers(data, FakeCtx(data)), [])

    def test_duplicates_not_flagged_for_default_branch_pushes(self):
        sha = "9" * 40
        data = Data("o/r", 30, runs=[run(0, 6, event="push", branch="main", sha=sha),
                                     run(0, 6, event="pull_request", branch="main", sha=sha)])
        self.assertEqual(D.duplicate_triggers(data, FakeCtx(data)), [])

    def test_paths_filter_is_heuristic_and_reports_confidence(self):
        runs = [run(i * 20, 5, event="push", branch="main") for i in range(5)]
        files = {r.id: ["README.md", "docs/guide.md"] for r in runs}
        data = Data("o/r", 30, runs=runs)
        ctx = FakeCtx(data, {CI: "on:\n  push:\n  pull_request:\njobs: {}\n"}, files)
        fs = D.paths_filters(data, ctx)
        self.assertEqual(len(fs), 1)
        f = fs[0]
        self.assertTrue(f.heuristic)
        self.assertEqual(f.confidence, "high")
        self.assertEqual(f.category, "estimated")
        self.assertIn("paths-ignore", f.fix_yaml)
        self.assertIn("docs/**", f.fix_yaml)

    def test_paths_filter_skipped_when_code_changes_or_filter_exists(self):
        runs = [run(0, 5, event="push", branch="main")]
        data = Data("o/r", 30, runs=runs)
        code = FakeCtx(data, {CI: "on:\n  push:\n"}, {runs[0].id: ["README.md", "src/app.py"]})
        self.assertEqual(D.paths_filters(data, code), [])
        has = FakeCtx(data, {CI: "on:\n  push:\n    paths-ignore:\n      - '**.md'\n"}, {runs[0].id: ["README.md"]})
        self.assertEqual(D.paths_filters(data, has), [])

    def test_paths_confidence_lowered_when_workflow_builds_docs(self):
        runs = [run(i * 20, 5, event="push", branch="main") for i in range(6)]
        files = {r.id: ["docs/a.md"] for r in runs}
        data = Data("o/r", 30, runs=runs)
        fs = D.paths_filters(data, FakeCtx(data, {CI: "on:\n  push:\njobs:\n  d:\n    steps:\n      - run: mkdocs build\n"}, files))
        self.assertEqual(fs[0].confidence, "low")

    def test_missing_cache_detects_setup_node_without_cache(self):
        txt = ("on: push\njobs:\n  t:\n    runs-on: ubuntu-latest\n    steps:\n"
               "      - uses: actions/checkout@v4\n"
               "      - uses: actions/setup-node@v4\n        with:\n          node-version: 20\n"
               "      - run: npm ci\n      - run: npm test\n")
        r = run(0, 5, jobs=[])
        r.jobs = [job(r.id, 0, 5, steps=[Step("Run actions/setup-node@v4", "success", T0, T0 + timedelta(seconds=30)),
                                         Step("Run npm ci", "success", T0, T0 + timedelta(seconds=120))])]
        data = Data("o/r", 30, runs=[r])
        fs = D.missing_caches(data, FakeCtx(data, {CI: txt}))
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0].category, "estimated")
        self.assertIn("cache: npm", fs[0].fix_yaml)
        self.assertGreater(fs[0].minutes, 0)

    def test_cache_present_means_no_finding(self):
        txt = "steps:\n  - uses: actions/setup-node@v4\n    with:\n      cache: npm\n  - run: npm ci\n"
        r = run(0, 5, jobs=[])
        r.jobs = [job(r.id, 0, 5, steps=[Step("Run npm ci", "success", T0, T0 + timedelta(seconds=90))])]
        data = Data("o/r", 30, runs=[r])
        self.assertEqual(D.missing_caches(data, FakeCtx(data, {CI: txt})), [])

    def test_cache_churn_flags_never_reused_keys(self):
        caches = [{"key": f"deps-Linux-{i:040x}", "created_at": "2026-12-01T10:00:00Z", "last_accessed_at": "2026-12-01T10:00:05Z"}
                  for i in range(6)]
        data = Data("o/r", 30, runs=[], caches=caches)
        fs = D.cache_churn(data, FakeCtx(data))
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0].confidence, "low")
        self.assertIn("restore-keys", fs[0].fix_yaml)

    def test_slow_docker_step_gets_cache_fix(self):
        r = run(0, 20, jobs=[])
        steps = [Step("Build and push Docker image", "success", T0, T0 + timedelta(minutes=8))]
        r2 = run(30, 20, jobs=[])
        r.jobs = [job(r.id, 0, 10, name="build", steps=steps)]
        r2.jobs = [job(r2.id, 30, 10, name="build", steps=steps)]
        data = Data("o/r", 30, runs=[r, r2])
        wf = ("jobs:\n  build:\n    steps:\n      - name: Build and push Docker image\n"
              "        uses: docker/build-push-action@v6\n        with:\n          push: true\n")
        fs = D.slow_steps(data, FakeCtx(data, {CI: wf}))
        self.assertEqual(len(fs), 1)
        self.assertIn("cache-from: type=gha", fs[0].fix_yaml)

    def test_every_finding_has_yaml_and_minutes(self):
        sha = "1" * 40
        data = Data("o/r", 30, runs=[run(0, 10), run(3, 10), run(0, 6, sha=sha), run(0, 6, event="pull_request", sha=sha, pr=1)])
        for f in D.run_all(data, FakeCtx(data)):
            self.assertTrue(f.fix_yaml.strip())
            self.assertGreater(f.minutes, 0)


class Regressions(unittest.TestCase):
    """One test per detector bug found by the hand-checked precision sample (examples/PRECISION.md)."""

    def test_job_that_never_got_a_runner_is_not_billed(self):
        from actionwaste.collect import parse_job
        j = parse_job({"id": 1, "name": "x", "conclusion": "cancelled", "started_at": "2026-12-13T04:07:58Z",
                       "completed_at": "2026-12-14T04:07:58Z", "labels": ["ubuntu-24.04"], "runner_name": "", "steps": []}, 9)
        self.assertEqual(j.minutes, 0)   # queued 24h then cancelled: GitHub bills nothing
        ran = parse_job({"id": 2, "name": "x", "conclusion": "success", "started_at": "2026-12-13T04:00:00Z",
                         "completed_at": "2026-12-13T04:03:10Z", "labels": [], "runner_name": "GitHub Actions 1",
                         "steps": [{"name": "s", "conclusion": "success", "started_at": None, "completed_at": None}]}, 9)
        self.assertEqual(ran.minutes, 4)

    def test_default_branch_pushes_with_pr_numbers_are_not_superseded(self):
        # pushes to the default branch list unrelated PRs in `pull_requests`; they must still be excluded
        a = run(0, 10, branch="main", pr=78)
        b = run(3, 10, branch="main", pr=78)
        data = Data("o/r", 30, default_branch="main", runs=[a, b])
        self.assertEqual(D.superseded_runs(data, FakeCtx(data)), [])

    def test_newer_run_that_never_ran_does_not_supersede(self):
        a = run(0, 30, branch="feat")
        b = run(5, 0, branch="feat", jobs=[])
        b.jobs = [job(b.id, 5, 1440, concl="cancelled")]
        b.jobs[0].ran = False
        data = Data("o/r", 30, runs=[a, b])
        self.assertEqual(D.superseded_runs(data, FakeCtx(data)), [])

    def test_matrix_legs_in_the_same_attempt_are_not_flaky(self):
        r = run(0, 5, sha="a1" * 20, jobs=[])
        r.jobs = [job(r.id, 0, 4, name="execute (a)", concl="failure"), job(r.id, 0, 1, name="execute (b)")]
        data = Data("o/r", 30, runs=[r])
        self.assertEqual(D.flaky_jobs(data, FakeCtx(data)), [])
        r2 = run(0, 5, sha="a2" * 20, jobs=[])    # even the same exact name in one attempt is not a retry
        r2.jobs = [job(r2.id, 0, 4, name="execute", concl="failure"), job(r2.id, 0, 1, name="execute")]
        data = Data("o/r", 30, runs=[r2])
        self.assertEqual(D.flaky_jobs(data, FakeCtx(data)), [])

    def test_txt_files_are_not_treated_as_docs(self):
        runs = [run(0, 5, event="push", branch="main")]
        data = Data("o/r", 30, runs=runs)
        ctx = FakeCtx(data, {CI: "on:\n  push:\n"}, {runs[0].id: ["crates/chain/test-checkpoints.txt"]})
        self.assertEqual(D.paths_filters(data, ctx), [])

    def test_only_build_push_action_steps_get_docker_cache_advice(self):
        steps = [Step("Build the Docker image", "success", T0, T0 + timedelta(minutes=8))]
        r, r2 = run(0, 10, jobs=[]), run(30, 10, jobs=[])
        r.jobs = [job(r.id, 0, 10, name="b", steps=steps)]
        r2.jobs = [job(r2.id, 30, 10, name="b", steps=steps)]
        data = Data("o/r", 30, runs=[r, r2])
        wf = "jobs:\n  b:\n    steps:\n      - name: Build the Docker image\n        run: docker build . -t x\n"
        self.assertEqual(D.slow_steps(data, FakeCtx(data, {CI: wf})), [])
        steps2 = [Step("Run pnpm --filter x run test:docker", "success", T0, T0 + timedelta(minutes=8))]
        r.jobs = [job(r.id, 0, 10, name="t", steps=steps2)]
        r2.jobs = [job(r2.id, 30, 10, name="t", steps=steps2)]
        wf2 = "jobs:\n  t:\n    steps:\n      - run: pnpm --filter x run test:docker\n"
        self.assertEqual(D.slow_steps(data, FakeCtx(data, {CI: wf2})), [])

    def test_global_installs_and_bare_setup_do_not_ask_for_a_dependency_cache(self):
        for txt in ("steps:\n  - uses: actions/setup-node@v4\n    with:\n      node-version: 20\n  - run: npm install -g skild@1\n",
                    "steps:\n  - uses: actions/setup-node@v4\n    with:\n      node-version: 20\n  - run: node scripts/cut.mjs\n"):
            r = run(0, 5, jobs=[])
            r.jobs = [job(r.id, 0, 5, steps=[Step("Run actions/setup-node@v4", "success", T0, T0 + timedelta(seconds=30)),
                                             Step("Run npm install -g skild@1", "success", T0, T0 + timedelta(seconds=60))])]
            data = Data("o/r", 30, runs=[r])
            self.assertEqual(D.missing_caches(data, FakeCtx(data, {CI: txt})), [], txt)

    def test_buildkit_managed_cache_entries_are_ignored(self):
        caches = [{"key": f"buildkit-blob-1-sha256:{i:064x}", "created_at": "2026-12-01T10:00:00Z",
                   "last_accessed_at": "2026-12-01T10:00:05Z"} for i in range(8)]
        data = Data("o/r", 30, runs=[], caches=caches)
        self.assertEqual(D.cache_churn(data, FakeCtx(data)), [])


class Policy(unittest.TestCase):
    """Detectors under the 60% precision bar are opt-in; unmeasured ones are labelled suggestions."""

    def _data(self):
        txt = ("steps:\n  - uses: actions/setup-node@v4\n    with:\n      node-version: 20\n  - run: npm ci\n")
        r = run(0, 5, jobs=[])
        r.jobs = [job(r.id, 0, 5, steps=[Step("Run npm ci", "success", T0, T0 + timedelta(seconds=120))])]
        caches = [{"key": f"deps-Linux-{i:040x}", "created_at": "2026-12-01T10:00:00Z", "last_accessed_at": "2026-12-01T10:00:05Z"}
                  for i in range(6)]
        data = Data("o/r", 30, runs=[r], caches=caches)
        return data, FakeCtx(data, {CI: txt})

    def test_experimental_detectors_are_off_by_default(self):
        data, ctx = self._data()
        kinds = {f.kind for f in D.run_all(data, ctx)}
        self.assertNotIn("no-cache", kinds)
        self.assertNotIn("cache-miss", kinds)

    def test_flag_enables_them_and_labels_them_as_suggestions(self):
        data, ctx = self._data()
        fs = D.run_all(data, ctx, include_experimental=True)
        self.assertEqual({f.kind for f in fs}, {"no-cache", "cache-miss"})
        self.assertTrue(all(f.suggestion for f in fs))
        from actionwaste.report import finding_dict, to_markdown
        pricing = Pricing(dict(FALLBACK_RATES), "t")
        self.assertTrue(finding_dict(fs[0], pricing)["suggestion"])
        self.assertIn("suggestion, review before applying", to_markdown(data, fs, pricing))

    def test_default_findings_are_not_labelled_suggestions(self):
        a, b = run(0, 10), run(3, 10)
        data = Data("o/r", 30, runs=[a, b])
        fs = D.run_all(data, FakeCtx(data, {CI: "on: push\njobs: {}"}))
        self.assertTrue(fs and not any(f.suggestion for f in fs))

    def test_cli_help_renders_and_has_the_flag(self):
        from actionwaste.cli import build_parser
        h = build_parser().format_help()
        self.assertIn("--include-experimental", h)

    def test_skipped_note_mentions_flag(self):
        self.assertIn("--include-experimental", D.skipped_note(False))
        self.assertIsNone(D.skipped_note(True))


class FixedAfterRound2(unittest.TestCase):
    """Fixes made after the round-2 precision check (examples/PRECISION.md). No new precision claim is attached to them."""

    def _flaky_pair(self, name, failing_step, sha):
        r1 = run(0, 6, sha=sha, concl="failure", jobs=[])
        r1.jobs = [job(r1.id, 0, 4, name=name, concl="failure",
                       steps=[Step(failing_step, "failure", T0, T0 + timedelta(minutes=3))])]
        r2 = run(10, 6, sha=sha)
        r2.jobs = [job(r2.id, 10, 4, name=name)]
        return Data("o/r", 30, runs=[r1, r2])

    def test_publish_release_deploy_flakes_are_investigate_with_no_retry(self):
        cases = [("build", "Publish to npm"), ("Release", "Run semantic-release"), ("pages", "Deploy to GitHub Pages"),
                 ("deploy", "Run script")]
        for i, (jobname, step) in enumerate(cases):
            data = self._flaky_pair(jobname, step, f"{i:040x}")
            fs = D.flaky_jobs(data, FakeCtx(data))
            self.assertEqual(len(fs), 1, (jobname, step))
            f = fs[0]
            self.assertTrue(f.investigate)
            self.assertEqual(f.fix_yaml, "")
            self.assertNotIn("retry", (f.fix_yaml + f.explanation.split("so no retry")[0]).lower().replace("retrying", ""))
            self.assertGreater(f.minutes, 0)                      # the waste is still counted
            from actionwaste.report import to_markdown, to_terminal
            pricing = Pricing(dict(FALLBACK_RATES), "t")
            md, term = to_markdown(data, fs, pricing), to_terminal(data, fs, pricing)
            self.assertIn("No fix suggested: investigate", md)
            self.assertNotIn("nick-fields/retry", md + term)
            self.assertIn("investigate", term)

    def test_ordinary_flaky_steps_still_get_the_retry_stopgap(self):
        data = self._flaky_pair("tests", "Run unit tests", "ab" * 20)
        f = D.flaky_jobs(data, FakeCtx(data))[0]
        self.assertFalse(f.investigate)
        self.assertIn("nick-fields/retry", f.fix_yaml)

    def test_gate_job_that_failed_after_an_upstream_failure_is_not_flaky(self):
        sha = "cd" * 20
        r = run(0, 12, sha=sha, jobs=[])
        r.jobs = [
            job(r.id, 0, 5, name="tests", concl="failure", attempt=1),                    # upstream, ends at minute 5
            job(r.id, 5, 0.2, name="All tests pass", concl="failure", attempt=1),         # gate starts after it, fails
            job(r.id, 7, 5, name="tests", attempt=2),
            job(r.id, 12, 0.2, name="All tests pass", attempt=2),
        ]
        data = Data("o/r", 30, runs=[r])
        fs = D.flaky_jobs(data, FakeCtx(data))
        self.assertEqual([f.title for f in fs], ["Flaky job 'tests'"])

    def test_late_starting_matrix_leg_is_not_mistaken_for_a_gate(self):
        sha = "ef" * 20
        r = run(0, 12, sha=sha, jobs=[])
        r.jobs = [job(r.id, 0, 3, name="test (a)", concl="failure"), job(r.id, 4, 3, name="test (b)", concl="failure"),
                  job(r.id, 8, 3, name="test (a)", attempt=2), job(r.id, 8, 3, name="test (b)", attempt=2)]
        data = Data("o/r", 30, runs=[r])
        self.assertEqual(sorted(f.title for f in D.flaky_jobs(data, FakeCtx(data))),
                         ["Flaky job 'test (a)'", "Flaky job 'test (b)'"])

    def test_superseded_savings_under_one_minute_per_job_are_not_reported(self):
        # 0.8-minute job cancelled after 0.3 minutes is still billed one whole minute: nothing saved
        a = run(0, 1, sha="1a" * 20, jobs=[])
        a.jobs = [job(a.id, 0, 0.8)]
        b = run(0.3, 1, sha="1b" * 20)
        data = Data("o/r", 30, runs=[a, b])
        self.assertEqual(D.superseded_runs(data, FakeCtx(data)), [])
        # 3-minute job cancelled after 2.5 minutes still bills 3 minutes: nothing saved
        c = run(100, 3, sha="1c" * 20, jobs=[])
        c.jobs = [job(c.id, 100, 3)]
        d = run(102.5, 3, sha="1d" * 20)
        data = Data("o/r", 30, runs=[c, d])
        self.assertEqual(D.superseded_runs(data, FakeCtx(data)), [])

    def test_superseded_counts_the_real_billed_difference_and_keeps_evidence_honest(self):
        a = run(0, 10, sha="2a" * 20)             # 10 billed minutes, cancelled at minute 3 => 3 billed, 7 saved
        b = run(3, 10, sha="2b" * 20)
        small = run(200, 0.5, sha="2c" * 20, jobs=[])     # sub-minute overlap in the same workflow
        small.jobs = [job(small.id, 200, 0.5)]
        small2 = run(200.2, 1, sha="2d" * 20)
        data = Data("o/r", 30, runs=[a, b, small, small2])
        fs = D.superseded_runs(data, FakeCtx(data, {CI: "on: push\njobs: {}"}))
        self.assertEqual(len(fs), 1)
        self.assertEqual(fs[0].minutes, 7)
        self.assertEqual(fs[0].count, 1)            # the sub-minute pair is not counted or listed as evidence
        self.assertEqual(len(fs[0].evidence), 1)


class RankingAndRunnerOS(unittest.TestCase):
    """Findings are ranked by estimated cost (per-OS rates), and the runner type is shown."""

    PRICING = Pricing(dict(FALLBACK_RATES), "test")

    @staticmethod
    def finding(title, sku_minutes, category="observed"):
        f = D.Finding(kind="superseded", title=title, workflow=CI, fix_yaml="x: 1", explanation="e", category=category)
        for i, (sku, m) in enumerate(sku_minutes.items()):
            f.add((title, i), m, sku)
        return f

    def order(self, findings, sort="cost"):
        return [f.title for f in D.sort_findings(findings, self.PRICING, sort)]

    def test_smaller_macos_finding_outranks_larger_linux_finding(self):
        linux = self.finding("linux 100", {"actions_linux": 100})       # $0.60
        mac = self.finding("macos 30", {"actions_macos": 30})           # $1.86
        self.assertEqual(self.order([linux, mac]), ["macos 30", "linux 100"])

    def test_sort_minutes_keeps_the_old_order(self):
        linux = self.finding("linux 100", {"actions_linux": 100})
        mac = self.finding("macos 30", {"actions_macos": 30})
        self.assertEqual(self.order([mac, linux], "minutes"), ["linux 100", "macos 30"])

    def test_observed_still_comes_before_estimated_and_ties_fall_back_to_minutes(self):
        est_mac = self.finding("estimated macos", {"actions_macos": 100}, "estimated")
        obs_linux = self.finding("observed linux", {"actions_linux": 5})
        self.assertEqual(self.order([est_mac, obs_linux]), ["observed linux", "estimated macos"])
        # equal cost (free runners at rate 0) -> more minutes first
        free = Pricing({"actions_linux": 0.0}, "t")
        a, b = self.finding("a 10", {"actions_linux": 10}), self.finding("b 20", {"actions_linux": 20})
        self.assertEqual([f.title for f in D.sort_findings([a, b], free, "cost")], ["b 20", "a 10"])

    def test_self_hosted_findings_rank_after_billed_ones_by_minutes(self):
        tiny_billed = self.finding("billed 1 linux min", {"actions_linux": 1})
        sh_big = self.finding("self-hosted 900", {"self_hosted": 900})
        sh_small = self.finding("self-hosted 50", {"self_hosted": 50})
        mac = self.finding("macos 10", {"actions_macos": 10})
        got = self.order([sh_small, sh_big, tiny_billed, mac])
        self.assertEqual(got, ["macos 10", "billed 1 linux min", "self-hosted 900", "self-hosted 50"])
        self.assertEqual(self.PRICING.cost(sh_big.sku_minutes), 0)

    def test_self_hosted_is_labelled_not_billed_in_both_reports(self):
        from actionwaste.report import to_markdown, to_terminal
        data = Data("o/r", 30, private=True)
        f = self.finding("sh", {"self_hosted": 40})
        md, term = to_markdown(data, [f], self.PRICING), to_terminal(data, [f], self.PRICING)
        self.assertIn("self-hosted (not billed)", md)
        self.assertIn("self-hosted (not billed)", term)
        self.assertIn("(not billed)", md.split("| # |")[1])        # also in the table's cost cell

    def test_public_repo_still_ranks_by_cost_if_private_and_says_so(self):
        from actionwaste.report import PUBLIC_NOTE, to_markdown, to_terminal
        data = Data("o/r", 30, private=False)
        linux = self.finding("linux 100", {"actions_linux": 100})
        mac = self.finding("macos 30", {"actions_macos": 30})
        fs = D.sort_findings([linux, mac], self.PRICING)
        self.assertEqual([f.title for f in fs], ["macos 30", "linux 100"])
        md, term = to_markdown(data, fs, self.PRICING), to_terminal(data, fs, self.PRICING)
        self.assertIn(PUBLIC_NOTE, md)
        self.assertIn(PUBLIC_NOTE, term)
        self.assertIn("$1.86", md)                                  # the "if private" cost, not $0
        private = to_markdown(Data("o/r", 30, private=True), fs, self.PRICING)
        self.assertNotIn(PUBLIC_NOTE, private)

    def test_mixed_os_finding_shows_a_breakdown_in_reports_and_json(self):
        from actionwaste.report import finding_dict, runner_text, to_markdown, to_terminal
        f = self.finding("mixed", {"actions_linux": 12, "actions_macos": 30, "macos_xl": 2})
        self.assertEqual(runner_text(f, self.PRICING), "macOS 32 min, Linux 12 min")
        d = finding_dict(f, self.PRICING)
        self.assertEqual(d["runner_os"], "macOS 32 min, Linux 12 min")
        self.assertEqual([(r["os"], r["minutes"]) for r in d["runner_breakdown"]], [("macOS", 32.0), ("Linux", 12.0)])
        self.assertAlmostEqual(d["runner_breakdown"][0]["cost_usd_estimate"], round(30 * 0.062 + 2 * 0.102, 2))
        data = Data("o/r", 30, private=True)
        self.assertIn("macOS 32 min, Linux 12 min", to_markdown(data, [f], self.PRICING))
        self.assertIn("macOS 32 min, Linux 12 min", to_terminal(data, [f], self.PRICING))

    def test_single_os_finding_shows_just_the_os_name(self):
        from actionwaste.report import runner_text
        for sku, label in [("actions_linux", "Linux"), ("actions_linux_arm", "Linux"), ("actions_windows", "Windows"),
                           ("actions_macos", "macOS"), ("macos_l", "macOS"), ("self_hosted", "self-hosted (not billed)")]:
            self.assertEqual(runner_text(self.finding("x", {sku: 3}), self.PRICING), label)

    def test_end_to_end_run_all_ranks_a_macos_workflow_above_a_bigger_linux_one(self):
        runs = []
        for path, labels, mins in ((".github/workflows/linux.yml", ("ubuntu-latest",), 100),
                                   (".github/workflows/mac.yml", ("macos-latest",), 30)):
            rid_a, rid_b = nid(), nid()
            a = run(0, mins, sha="a" * 40, path=path, jobs=[])
            a.jobs = [job(a.id, 0, mins, labels=labels)]
            b = run(1, mins, sha="b" * 40, path=path)
            runs += [a, b]
        data = Data("o/r", 30, runs=runs)
        texts = {".github/workflows/linux.yml": "on: push\njobs: {}", ".github/workflows/mac.yml": "on: push\njobs: {}"}
        by_cost = D.run_all(data, FakeCtx(data, texts), pricing=self.PRICING)
        self.assertEqual([f.workflow for f in by_cost], [".github/workflows/mac.yml", ".github/workflows/linux.yml"])
        by_minutes = D.run_all(data, FakeCtx(data, texts), pricing=self.PRICING, sort="minutes")
        self.assertEqual([f.workflow for f in by_minutes], [".github/workflows/linux.yml", ".github/workflows/mac.yml"])

    def test_json_records_the_sort_mode_and_cli_flag_defaults_to_cost(self):
        from actionwaste.cli import build_parser
        self.assertEqual(build_parser().parse_args(["o/r"]).sort, "cost")
        self.assertEqual(build_parser().parse_args(["o/r", "--sort", "minutes"]).sort, "minutes")
        data = Data("o/r", 30, private=True)
        self.assertEqual(json.loads(to_json(data, [], self.PRICING))["sort"], "cost")
        self.assertEqual(json.loads(to_json(data, [], self.PRICING, "minutes"))["sort"], "minutes")


class Yaml(unittest.TestCase):
    def test_triggers_and_paths(self):
        self.assertEqual(Y.triggers("on: [push, pull_request]\njobs: {}"), {"push", "pull_request"})
        self.assertTrue(Y.has_paths_filter("on:\n  push:\n    paths:\n      - 'src/**'\n"))
        self.assertFalse(Y.has_paths_filter("on:\n  push:\njobs:\n  a:\n    with:\n      paths: x\n"))

    def test_steps_and_api_names(self):
        st = Y.steps("jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v4\n      - name: Install\n        run: npm ci\n      - run: |\n          make test\n")
        self.assertEqual([Y.api_step_name(s) for s in st], ["Run actions/checkout@v4", "Install", "Run make test"])


class Pricing_(unittest.TestCase):
    HTML = ('<table><tr><th>OS</th><th>SKU</th><th>Rate</th></tr>'
            '<tr><td>Linux 2-core (x64)</td><td><code>actions_linux</code></td><td>$0.006</td></tr>'
            '<tr><td>Windows 2-core (x64)</td><td><code>actions_windows</code></td><td>$0.010</td></tr>'
            '<tr><td>macOS</td><td><code>actions_<wbr/>macos</code></td><td>$0.062</td></tr></table>')

    def test_parse_html(self):
        r = parse_pricing_html(self.HTML)
        self.assertEqual(r, {"actions_linux": 0.006, "actions_windows": 0.010, "actions_macos": 0.062})

    def test_live_then_fallback(self):
        tmp = Path(__file__).parent / "_p.json"
        try:
            p = load_pricing(cache_file=tmp, fetch=lambda: self.HTML)
            self.assertTrue(p.live)
            tmp.unlink()
            p = load_pricing(cache_file=tmp, fetch=lambda: (_ for _ in ()).throw(OSError("down")))
            self.assertFalse(p.live)
            self.assertIn("fallback", p.source)
        finally:
            tmp.unlink(missing_ok=True)

    def test_sku_mapping_and_cost(self):
        self.assertEqual(sku_for_labels(["ubuntu-latest"]), "actions_linux")
        self.assertEqual(sku_for_labels(["windows-2022"]), "actions_windows")
        self.assertEqual(sku_for_labels(["macos-14"]), "actions_macos")
        self.assertEqual(sku_for_labels(["self-hosted", "linux"]), "self_hosted")
        p = Pricing(dict(FALLBACK_RATES), "test")
        self.assertAlmostEqual(p.cost({"actions_linux": 100, "self_hosted": 50}), 0.6)


class Api(unittest.TestCase):
    def test_rate_limit_waits_then_retries(self):
        api = GhApi(use_cache=False, max_wait=100, log=lambda m: None)
        calls = []

        def fake_run(args, **kw):
            calls.append(args)
            if args[:3] == ["gh", "api", "rate_limit"]:
                return subprocess.CompletedProcess(args, 0, json.dumps({"resources": {"core": {"remaining": 0, "reset": 0}}}), "")
            if sum(1 for c in calls if c[2] != "rate_limit") == 1:
                return subprocess.CompletedProcess(args, 1, "", "gh: API rate limit exceeded (HTTP 403)")
            return subprocess.CompletedProcess(args, 0, '{"ok": true}', "")

        with mock.patch("subprocess.run", fake_run), mock.patch("time.sleep") as sl:
            self.assertEqual(api.get("repos/o/r"), {"ok": True})
            sl.assert_called()

    def test_rate_limit_too_long_raises(self):
        api = GhApi(use_cache=False, max_wait=10, log=lambda m: None)
        far = 4102444800

        def fake_run(args, **kw):
            if args[2] == "rate_limit":
                return subprocess.CompletedProcess(args, 0, json.dumps({"resources": {"core": {"reset": far}}}), "")
            return subprocess.CompletedProcess(args, 1, "", "API rate limit exceeded (HTTP 403)")

        with mock.patch("subprocess.run", fake_run):
            with self.assertRaises(RateLimited):
                api.get("repos/o/r")

    def test_cache_avoids_second_call(self):
        tmp = Path(__file__).parent / "_cache"
        n = []

        def fake_run(args, **kw):
            n.append(1)
            return subprocess.CompletedProcess(args, 0, '{"a": 1}', "")

        try:
            api = GhApi(cache_dir=tmp, log=lambda m: None)
            with mock.patch("subprocess.run", fake_run):
                api.get("repos/o/r/x")
                api.get("repos/o/r/x")
            self.assertEqual(len(n), 1)
            self.assertEqual(api.cache_hits, 1)
        finally:
            for f in tmp.glob("*.json"):
                f.unlink()
            tmp.rmdir()

    def test_token_is_never_requested(self):
        # the wrapper only ever shells out to `gh api ...`; it never asks for `gh auth token`
        api = GhApi(use_cache=False)
        args = api._args("repos/o/r", {"a": "b"}, False)
        self.assertEqual(args[:3], ["gh", "api", "-X"])
        self.assertNotIn("token", " ".join(args).lower())


class EndToEnd(unittest.TestCase):
    """Replays real responses recorded from a public repo (tests/fixtures/cli_cli.json)."""

    FIX = Path(__file__).parent / "fixtures" / "cli_cli.json"

    def test_collect_and_report_from_recorded_responses(self):
        api = ReplayApi(self.FIX)
        now = datetime(2026, 12, 13, tzinfo=timezone.utc)
        data = collect(api, "cli/cli", days=14, max_runs=25, now=now)
        self.assertGreater(len(data.runs), 5)
        self.assertTrue(all(r.jobs for r in data.runs))
        ctx = Context(api, data, 10)
        findings = D.run_all(data, ctx)
        pricing = Pricing(dict(FALLBACK_RATES), "pinned fallback (test)")
        doc = json.loads(to_json(data, findings, pricing))
        self.assertEqual(doc["repo"], "cli/cli")
        self.assertIn("ESTIMATES", doc["disclaimer"])
        md = to_markdown(data, findings, pricing)
        self.assertIn("ESTIMATES", md)
        self.assertIn("estimate", md.lower())
        totals(findings, pricing)

    def test_cli_json_output(self):
        import io, contextlib
        api = ReplayApi(self.FIX)
        buf = io.StringIO()
        real_collect = collect
        with mock.patch("actionwaste.cli.GhApi", lambda **kw: api), \
             mock.patch("actionwaste.cli.collect", lambda a, r, d, m, progress=None: real_collect(a, r, d, m, now=datetime(2026, 12, 13, tzinfo=timezone.utc))), \
             contextlib.redirect_stdout(buf):
            rc = main(["cli/cli", "--days", "14", "--max-runs", "25", "--json", "--offline-pricing"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(buf.getvalue())["repo"], "cli/cli")


if __name__ == "__main__":
    unittest.main()
