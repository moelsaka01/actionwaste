"""Waste detectors. Each returns Findings that carry a ready-to-paste YAML fix."""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field

from . import yamlscan as y
from .collect import Context, Data, billed_minutes, median
from .pricing import FALLBACK_RATES, Pricing


@dataclass
class Finding:
    kind: str
    title: str
    workflow: str                      # workflow file path, e.g. .github/workflows/ci.yml
    fix_yaml: str                      # ready-to-paste change
    explanation: str
    category: str = "observed"         # observed | estimated
    confidence: str = "high"           # high | medium | low
    heuristic: bool = False
    units: dict = field(default_factory=dict)       # key -> (minutes saved, sku); dedupes overlapping findings
    sku_minutes: dict = field(default_factory=dict) # sku -> minutes saved (for cost)
    evidence: list = field(default_factory=list)
    count: int = 0
    meta: dict = field(default_factory=dict)
    investigate: bool = False          # observed waste with no safe automatic fix: look into it, nothing to paste
    suggestion: bool = False           # measured precision below the bar (or unmeasured): review before applying

    @property
    def minutes(self) -> float:
        return round(sum(m for m, _ in self.units.values()), 1)

    def add(self, key, minutes, sku):
        if minutes <= 0:
            return
        self.units[key] = (self.units.get(key, (0, sku))[0] + minutes, sku)
        self.sku_minutes[sku] = self.sku_minutes.get(sku, 0) + minutes


def _wf_name(runs):
    return runs[0].name or runs[0].path


# ---------------------------------------------------------------- superseded
def superseded_runs(data: Data, ctx: Context):
    """Runs still going when a newer push to the same branch/PR started the same workflow."""
    groups = defaultdict(list)
    for r in data.runs:
        if r.event == "push":
            if r.branch != data.default_branch:   # pushes carry unrelated PR numbers, so group by branch only
                groups[(r.path, r.event, r.branch)].append(r)
        elif r.event in ("pull_request", "pull_request_target"):
            groups[(r.path, r.event, r.pr or r.branch)].append(r)
    per_wf = defaultdict(lambda: None)
    for (path, event, ref), runs in groups.items():
        if event == "push" and ref == data.default_branch:
            continue  # every default-branch commit usually deserves its own result
        runs.sort(key=lambda r: r.created)
        for i, r in enumerate(runs[:-1]):
            newer = next((n for n in runs[i + 1:] if n.sha != r.sha and n.created < r.updated and n.minutes > 0), None)  # the newer run must really have run
            if not newer:
                continue
            saved_jobs = []
            for j in r.jobs:
                if j.minutes and j.started and j.completed and newer.created < j.completed:
                    # cancelling at newer.created would have billed only the time elapsed so far (rounded up per job)
                    elapsed = max(0.0, (newer.created - j.started).total_seconds())
                    saved = j.minutes - billed_minutes(elapsed)
                    if saved >= 1:                      # never report under 1 minute saved per job
                        saved_jobs.append((j, saved))
            if not saved_jobs:
                continue
            f = per_wf[path]
            if f is None:
                f = per_wf[path] = Finding(
                    kind="superseded", workflow=path,
                    title=f"Superseded runs in '{_wf_name(runs)}'", fix_yaml="", explanation="")
            for j, saved in saved_jobs:
                f.add(("job", j.id), saved, j.sku)
            f.count += 1
            if len(f.evidence) < 4:
                f.evidence.append(f"run #{r.id} ({r.event} on {ref}) was still running when a newer push started run #{newer.id}")
    out = []
    for path, f in per_wf.items():
        text = ctx.workflow_text(path)
        if text and y.has_concurrency_cancel(text):
            continue
        if f.minutes <= 0:
            continue
        f.explanation = (f"{f.count} runs kept running after a newer push to the same branch/PR had already started the "
                         "same workflow. A concurrency group cancels the older run. Default-branch pushes are excluded "
                         "from the savings on purpose.")
        f.fix_yaml = ("# add at the top level of " + path + "\n"
                      "concurrency:\n"
                      "  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}\n"
                      f"  cancel-in-progress: ${{{{ github.ref != 'refs/heads/{data.default_branch}' }}}}\n")
        out.append(f)
    return out


# ------------------------------------------------------------------- flaky
RISKY_RE = re.compile(r"publish|release|deploy", re.I)   # steps that must never be retried automatically


def _failed_after_upstream(run, job) -> bool:
    """True when another job of the same run attempt had already failed by the time ``job`` started.

    Legs of the same matrix job (same base name) never count as upstream of each other; a gate that `needs:` the failed job does.
    """
    if not job.started:
        return False
    return any(k.id != job.id and k.base_name != job.base_name and k.attempt == job.attempt
               and k.conclusion == "failure" and k.completed
               and (job.started - k.completed).total_seconds() >= -2 for k in run.jobs)


def flaky_jobs(data: Data, ctx: Context):
    """A job that failed and later passed for the same commit (rerun or re-triggered)."""
    by_key = defaultdict(list)
    for r in data.runs:
        for j in r.jobs:
            if j.conclusion in ("failure", "success"):
                if j.conclusion == "failure" and _failed_after_upstream(r, j):
                    continue   # a gate/aggregator that failed because something upstream failed is not itself flaky
                by_key[(r.path, r.sha, j.name)].append((r.id, j.attempt, r, j))
    per = defaultdict(lambda: defaultdict(lambda: {"fails": [], "steps": defaultdict(int)}))
    for (path, sha, job), items in by_key.items():
        items.sort(key=lambda t: (t[0], t[1]))
        ok_keys = [(t[0], t[1]) for t in items if t[3].conclusion == "success"]
        if not ok_keys:
            continue
        # a failure only counts when a *later* attempt/run passed; same-attempt matrix legs are not flaky
        fails = [t for t in items if t[3].conclusion == "failure" and (t[0], t[1]) < max(ok_keys)]
        if not fails:
            continue
        slot = per[path][job]
        for _, _, r, j in fails:
            slot["fails"].append((sha, j))
            for s in j.steps:
                if s.conclusion == "failure":
                    slot["steps"][s.name] += 1
    out = []
    for path, jobs in per.items():
        for job, slot in jobs.items():
            shas = {sha for sha, _ in slot["fails"]}
            if not slot["fails"]:
                continue
            step = max(slot["steps"], key=slot["steps"].get) if slot["steps"] else None
            f = Finding(kind="flaky", workflow=path, title=f"Flaky job '{job}'",
                        fix_yaml="", explanation="", count=len(shas))
            for sha, j in slot["fails"]:
                f.add(("job", j.id), j.minutes, j.sku)
            if f.minutes <= 0:
                continue
            f.evidence = [f"{len(shas)} commit(s) where '{job}' failed and then passed without code changes" +
                          (f"; usually failing in step '{step}'" if step else "")]
            if RISKY_RE.search(job) or (step and RISKY_RE.search(step)):
                f.investigate = True
                f.title = f"Flaky job '{job}': investigate"
                f.explanation = ("This job failed and later passed for the same commit, and it publishes, releases or deploys. "
                                 "Retrying such steps automatically can publish or deploy twice, so no retry is suggested. "
                                 "Find out why it failed (credentials, registry or network errors, ordering with other jobs) "
                                 "and make the step safe to repeat before considering any retry.")
                f.fix_yaml = ""
                out.append(f)
                continue
            f.explanation = ("These failures were wasted runs: the same commit passed later. Retry the unstable step as a stop-gap "
                             "(and fix or quarantine the underlying test); this keeps the job from needing a manual rerun.")
            target = step or "<the failing step>"
            f.fix_yaml = ("# in " + path + ", job '" + job + "': wrap the unstable step (stop-gap, then fix the root cause)\n"
                          f"- name: {target}\n"
                          "  uses: nick-fields/retry@v3\n"
                          "  with:\n"
                          "    timeout_minutes: 10\n"
                          "    max_attempts: 2\n"
                          "    command: <the command from the original step>\n")
            out.append(f)
    return out


# -------------------------------------------------------- duplicate triggers
def _ran(run):
    """job base name -> job with the most minutes, for jobs that actually executed (not skipped)."""
    out = {}
    for j in run.jobs:
        if j.minutes and (j.base_name not in out or j.minutes > out[j.base_name].minutes):
            out[j.base_name] = j
    return out


def duplicate_triggers(data: Data, ctx: Context):
    """Jobs that ran for the same commit under both push and pull_request.

    Only jobs that really executed in both runs count (skipped jobs cost nothing), and the cheaper
    copy is the waste. Workflows that already skip one side with an `if:` are handled correctly.
    """
    by = defaultdict(lambda: defaultdict(list))
    for r in data.runs:
        if r.event in ("push", "pull_request"):
            by[(r.path, r.sha)][r.event].append(r)
    per = {}
    for (path, sha), ev in by.items():
        for push in ev.get("push", []):
            if push.branch == data.default_branch:
                continue
            for pr in ev.get("pull_request", []):
                a, b = _ran(push), _ran(pr)
                dup = set(a) & set(b)
                if not dup:
                    continue
                f = per.get(path)
                if f is None:
                    f = per[path] = Finding(kind="duplicate", workflow=path,
                                            title=f"Duplicate push + pull_request runs in '{push.name or path}'",
                                            fix_yaml="", explanation="")
                    f.meta = {"dup_jobs": defaultdict(int), "push_only": set(), "all_push": set()}
                for name in dup:
                    cheaper = a[name] if a[name].minutes <= b[name].minutes else b[name]
                    f.add(("job", cheaper.id), cheaper.minutes, cheaper.sku)
                    f.meta["dup_jobs"][name] += 1
                f.meta["all_push"] |= set(a)
                f.count += 1
                if len(f.evidence) < 4:
                    f.evidence.append(f"commit {sha[:7]} on '{push.branch}': {', '.join(sorted(dup))[:90]} ran in push run #{push.id} "
                                      f"and again in pull_request run #{pr.id}")
    out = []
    for path, f in per.items():
        if f.minutes <= 0:
            continue
        dup_jobs = sorted(f.meta["dup_jobs"])
        everything_dup = f.meta["all_push"] <= set(dup_jobs)
        text = ctx.workflow_text(path) or ""
        if everything_dup:
            f.explanation = (f"{f.count} commits ran the same jobs twice, once for the branch push and once for its pull request. "
                             "Limit `push` to the default branch so branch pushes are built only through their PR. "
                             "Check first that nothing relies on branch-push runs (for example branches without PRs).")
            f.fix_yaml = ("# replace the `on:` block in " + path + "\n"
                          "on:\n  push:\n    branches: [" + data.default_branch + "]\n  pull_request:\n")
        else:
            f.confidence = "medium"
            already = "github.event_name" in text
            f.explanation = (f"{f.count} commits ran these jobs under both triggers: {', '.join(dup_jobs)}. Other jobs in this workflow "
                             "run only once"
                             + (" (the workflow already guards them with `github.event_name` conditions)" if already else "")
                             + ", so dropping the `push` trigger would be wrong here. Add a condition to just the duplicated job(s). "
                             "This may be intentional (for example a job that publishes a PR preview), so check what it does before applying.")
            f.fix_yaml = ("# in " + path + ", on each duplicated job (" + ", ".join(dup_jobs) + "):\n"
                          "jobs:\n  <job>:\n"
                          "    # run on push for in-repo branches; on pull_request only for forks\n"
                          "    if: github.event_name == 'push' || github.event.pull_request.head.repo.full_name != github.repository\n")
        out.append(f)
    return out


# ------------------------------------------------------------ paths (heuristic)
NON_CODE = re.compile(r"(\.(md|mdx|rst|png|jpg|jpeg|gif|svg|ico)$)|^docs?/|^LICENSE|^CODEOWNERS$|^\.github/(ISSUE_TEMPLATE|PULL_REQUEST_TEMPLATE|FUNDING)", re.I)


def paths_filters(data: Data, ctx: Context):
    """HEURISTIC: runs triggered only by files that look unrelated to the build."""
    by_wf = defaultdict(list)
    for r in data.runs:
        if r.event in ("push", "pull_request"):
            by_wf[r.path].append(r)
    out = []
    for path, runs in by_wf.items():
        text = ctx.workflow_text(path)
        if not text or y.has_paths_filter(text) or not ({"push", "pull_request"} & y.triggers(text)):
            continue
        sample, hits = 0, []
        for r in sorted(runs, key=lambda r: r.created, reverse=True):
            files = ctx.changed_files(r)
            if not files:
                continue
            sample += 1
            if all(NON_CODE.search(f) for f in files):
                hits.append((r, files))
        if not hits:
            continue
        refers_docs = bool(re.search(r"docs?/|\.md\b|mkdocs|sphinx|docusaurus|markdownlint|vale", text, re.I))
        n = len(hits)
        conf = "high" if n >= 5 and not refers_docs else "medium" if n >= 2 and not refers_docs else "low"
        f = Finding(kind="paths", workflow=path, title=f"Runs on changes that can't affect '{runs[0].name or path}'",
                    fix_yaml="", explanation="", category="estimated", confidence=conf, heuristic=True, count=n)
        pats, exts = set(), set()
        for r, files in hits:
            for j in r.jobs:
                f.add(("job", j.id), j.minutes, j.sku)
            for fn in files:
                m = re.search(r"\.([A-Za-z0-9]+)$", fn)
                if fn.lower().startswith(("docs/", "doc/")):
                    pats.add("docs/**")
                elif m and m.group(1).lower() in ("md", "mdx", "rst"):
                    exts.add(f"**.{m.group(1).lower()}")
                elif m:
                    exts.add(f"**.{m.group(1).lower()}")
        pats |= exts
        if f.minutes <= 0:
            continue
        pats_yaml = "\n".join(f"      - '{p}'" for p in sorted(pats))
        f.evidence = [f"{n} of {sample} runs with known changed files touched only docs/media files, e.g. "
                      + ", ".join(sorted({fn for _, fs in hits[:3] for fn in fs})[:4])]
        f.explanation = ("HEURISTIC. These runs changed only documentation/media files. Review before applying: if this "
                         "workflow builds docs, checks links, or a required status check depends on it, a `paths-ignore` "
                         "filter will leave the check pending on docs-only PRs." +
                         (" The workflow mentions docs, so confidence is lowered." if refers_docs else ""))
        f.fix_yaml = ("# add under the push / pull_request triggers in " + path + "\n"
                      "on:\n  push:\n    paths-ignore:\n" + pats_yaml + "\n"
                      "  pull_request:\n    paths-ignore:\n" + pats_yaml + "\n")
        out.append(f)
    return out


# ------------------------------------------------------------------- caches
def _step_seconds(data: Data, wanted: set[str]):
    """Total seconds and per-sku seconds of API steps whose name is in ``wanted`` (lowercased)."""
    secs, per_sku, n = 0.0, defaultdict(float), 0
    for r in data.runs:
        for j in r.jobs:
            for s in j.steps:
                if s.name.lower() in wanted and s.seconds > 0:
                    secs += s.seconds
                    per_sku[j.sku] += s.seconds
                    n += 1
    return secs, per_sku, n


def missing_caches(data: Data, ctx: Context):
    SAVE = 0.7  # assume a warm cache removes ~70% of dependency-install time (assumption)
    out = []
    for path in sorted({r.path for r in data.runs}):
        text = ctx.workflow_text(path)
        if not text or y.uses_cache_anywhere(text):
            continue
        wanted, kinds, fixes = set(), [], []
        all_steps = y.steps(text)
        has_install = any(y.is_dependency_install(s["run"]) for s in all_steps)
        for s in all_steps:
            name = y.api_step_name(s)
            if not name:
                continue
            base = (s["uses"] or "").split("@")[0]
            if base in y.SETUP_CACHE_KEYS:
                if not has_install:
                    continue  # setup-* alone installs nothing that a cache would speed up
                wanted.add(name.lower())
                lang = base.split("setup-")[-1]
                kinds.append(f"{base} without `{y.SETUP_CACHE_KEYS[base]}`")
                if base == "actions/setup-node":
                    fixes.append("- uses: actions/setup-node@v4\n  with:\n    node-version: <keep your version>\n    cache: npm   # or yarn / pnpm")
                elif base == "actions/setup-python":
                    fixes.append("- uses: actions/setup-python@v5\n  with:\n    python-version: <keep your version>\n    cache: pip   # or pipenv / poetry")
                elif base == "actions/setup-java":
                    fixes.append("- uses: actions/setup-java@v4\n  with:\n    distribution: <keep>\n    java-version: <keep>\n    cache: maven   # or gradle")
                elif base == "ruby/setup-ruby":
                    fixes.append("- uses: ruby/setup-ruby@v1\n  with:\n    bundler-cache: true")
                elif base == "astral-sh/setup-uv":
                    fixes.append("- uses: astral-sh/setup-uv@v5\n  with:\n    enable-cache: true")
                else:
                    fixes.append(f"- uses: {base}@<keep>\n  with:\n    cache: true   # {lang}")
            elif y.is_dependency_install(s["run"]):
                wanted.add(name.lower())
                kinds.append(f"`{s['run'][:40]}` with no dependency cache")
                if re.search(r"cargo", s["run"]):
                    fixes.append("- uses: Swatinem/rust-cache@v2")
                elif re.search(r"go mod|go (build|test)", s["run"]):
                    fixes.append("- uses: actions/setup-go@v5\n  with:\n    go-version-file: go.mod\n    cache: true")
                else:
                    fixes.append("- uses: actions/cache@v4\n  with:\n    path: <package cache dir, e.g. ~/.npm or ~/.cache/pip>\n"
                                 "    key: ${{ runner.os }}-deps-${{ hashFiles('**/<lockfile>') }}\n"
                                 "    restore-keys: |\n      ${{ runner.os }}-deps-")
        if not wanted:
            continue
        secs, per_sku, n = _step_seconds(data, wanted)
        if n == 0:
            continue
        f = Finding(kind="no-cache", workflow=path, title=f"Dependency setup without a cache in '{path}'",
                    fix_yaml="", explanation="", category="estimated", confidence="medium", count=n)
        for sku, s in per_sku.items():
            f.add(("cache", path, sku), round(s / 60 * SAVE, 1), sku)
        f.evidence = [f"{n} executions of {len(wanted)} setup/install step(s) took {secs / 60:.0f} min in total: " + "; ".join(dict.fromkeys(kinds))]
        f.explanation = (f"Estimate: a warm cache typically removes about {int(SAVE * 100)}% of dependency-install time "
                         "(an assumption, not a measurement). Add the cache option shown below to the matching step.")
        f.fix_yaml = "# in " + path + "\n" + "\n".join(dict.fromkeys(fixes)) + "\n"
        if f.minutes > 0:
            out.append(f)
    return out


def cache_churn(data: Data, ctx: Context):
    """Cache entries created and never read again suggest keys that always miss."""
    groups = defaultdict(list)
    for c in data.caches:
        prefix = re.sub(r"[-_.]?[0-9a-f]{12,}$|[-_.]\d{6,}$", "", c["key"])
        groups[prefix].append(c)
    wanted = {"post run actions/cache@v4", "post run actions/cache@v3"}
    install_secs = []
    for r in data.runs:
        for j in r.jobs:
            for s in j.steps:
                if re.search(r"install|dependenc|restore|set up (node|python|java|ruby|go)", s.name, re.I) and s.seconds > 5:
                    install_secs.append(s.seconds)
    typical = median(install_secs, 60.0)
    out = []
    for prefix, cs in groups.items():
        if len(cs) < 5 or prefix.startswith(("setup-", "buildkit")):
            continue  # setup-* actions and BuildKit's gha cache manage their own keys; nothing to paste there
        from .collect import ts
        unused = [c for c in cs if (ts(c["last_accessed_at"]) - ts(c["created_at"])).total_seconds() < 120]
        if len(unused) / len(cs) < 0.7:
            continue
        f = Finding(kind="cache-miss", workflow="(cache key: " + prefix + ")",
                    title=f"Cache '{prefix}' is written but almost never reused",
                    fix_yaml="", explanation="", category="estimated", confidence="low", count=len(unused))
        f.add(("cachemiss", prefix), round(len(unused) * typical / 60, 1), "actions_linux")
        f.evidence = [f"{len(unused)} of {len(cs)} caches with this key prefix were never read after being saved"]
        f.explanation = ("Each entry that is never restored means a run that rebuilt everything. This usually means the key "
                         "contains something unique per run (a SHA, run id, or timestamp). Use a key based on the lockfile and a "
                         "`restore-keys` fallback. Estimated using the median install-step duration seen in these runs; low confidence.")
        f.fix_yaml = ("- uses: actions/cache@v4\n  with:\n    path: <same path as today>\n"
                      f"    key: ${{{{ runner.os }}}}-{prefix.rstrip('-_.') or 'deps'}-${{{{ hashFiles('**/<lockfile>') }}}}\n"
                      f"    restore-keys: |\n      ${{{{ runner.os }}}}-{prefix.rstrip('-_.') or 'deps'}-\n")
        out.append(f)
    return out


# --------------------------------------------------------------- slow steps
SLOW_RULES = [
    ("docker", re.compile(r"docker|build and push|buildx", re.I), 0.5,
     "# in the docker/build-push-action step\n  with:\n    cache-from: type=gha\n    cache-to: type=gha,mode=max\n",
     "Docker builds can reuse layers through the GitHub cache backend (assumed ~50% faster on warm cache)."),
    ("checkout", re.compile(r"^(run )?actions/checkout", re.I), 0.5,
     "- uses: actions/checkout@v4\n  with:\n    fetch-depth: 1\n    # sparse-checkout: <only the dirs this job needs>\n",
     "Shallow/sparse checkout cuts clone time on big repos."),
]


def _uses_of(text: str, api_name: str) -> str:
    for s in y.steps(text):
        if y.api_step_name(s) == api_name:
            return s["uses"] or ""
    return ""


def slow_steps(data: Data, ctx: Context):
    agg = defaultdict(lambda: {"secs": [], "sku": defaultdict(float), "wf": ""})
    for r in data.runs:
        for j in r.jobs:
            for s in j.steps:
                if s.name in ("Set up job", "Complete job") or s.name.startswith("Post "):
                    continue
                a = agg[(r.path, j.base_name, s.name)]
                a["secs"].append(s.seconds)
                a["sku"][j.sku] += s.seconds
                a["wf"] = r.name
    out, cache_text = [], {}
    for (path, job, step), a in sorted(agg.items(), key=lambda kv: -sum(kv[1]["secs"])):
        total_min = sum(a["secs"]) / 60
        if median(a["secs"]) < 60 or total_min < 10:
            continue
        for kind, rx, save, yaml_fix, why in SLOW_RULES:
            if not rx.search(step):
                continue
            text = ctx.workflow_text(path) or ""
            if kind == "docker" and ("cache-from" in text or not _uses_of(text, step).startswith("docker/build-push-action")):
                break  # only build-push-action steps can take cache-from; `docker build` / compose / test scripts cannot
            if kind == "checkout" and "fetch-depth" in text:
                break
            f = Finding(kind="slow-step", workflow=path, title=f"Slow step '{step}' in job '{job}'",
                        fix_yaml=f"# {path}, job '{job}'\n" + yaml_fix, explanation=why, category="estimated",
                        confidence="low", count=len(a["secs"]))
            for sku, s in a["sku"].items():
                f.add(("slow", path, job, step, sku), round(s / 60 * save, 1), sku)
            f.evidence = [f"median {median(a['secs']) / 60:.1f} min, {total_min:.0f} min total over {len(a['secs'])} runs"]
            out.append(f)
            break
        if len(out) >= 8:
            break
    return out


# Detectors whose measured precision was under 60% in the round-2 hand check (examples/PRECISION.md).
# They are off by default and enabled with --include-experimental.
EXPERIMENTAL = {
    "no-cache": (missing_caches, "missing-dependency-cache check (measured precision 25%)"),
    "cache-miss": (cache_churn, "cache-never-read check (measured precision 0%)"),
}
# No post-fix measurement yet: findings are shown, labelled "suggestion, review before applying".
SUGGESTION_ONLY = {"slow-step"}
DEFAULT = [superseded_runs, flaky_jobs, duplicate_triggers, paths_filters, slow_steps]
ALL = DEFAULT + [fn for fn, _ in EXPERIMENTAL.values()]


def skipped_note(include_experimental: bool) -> str | None:
    if include_experimental:
        return None
    return ("Not run by default: " + "; ".join(d for _, d in EXPERIMENTAL.values())
            + ". Enable with --include-experimental.")


def is_self_hosted_only(f: Finding) -> bool:
    return bool(f.sku_minutes) and all(sku == "self_hosted" for sku in f.sku_minutes)


def sort_findings(findings, pricing: Pricing, sort: str = "cost"):
    """Order findings. ``cost`` (default): observed before estimated, then estimated cost descending
    (minutes break ties), with self-hosted-only findings (cost $0, but they still burn time and queue
    capacity) after the billed ones, ranked by minutes. ``minutes``: observed before estimated, then minutes."""
    if sort == "minutes":
        return sorted(findings, key=lambda f: (f.category != "observed", -f.minutes))
    return sorted(findings, key=lambda f: (f.category != "observed", is_self_hosted_only(f),
                                           -pricing.cost(f.sku_minutes), -f.minutes))


def run_all(data: Data, ctx: Context, include_experimental: bool = False,
            pricing: Pricing | None = None, sort: str = "cost"):
    findings = []
    for d in (ALL if include_experimental else DEFAULT):
        findings.extend(d(data, ctx))
    for f in findings:
        if f.kind in EXPERIMENTAL or f.kind in SUGGESTION_ONLY:
            f.suggestion = True
    return sort_findings(findings, pricing or Pricing(dict(FALLBACK_RATES), "pinned"), sort)
