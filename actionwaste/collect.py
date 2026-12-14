"""Collect workflow runs, jobs, workflow files, caches and changed files."""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from .ghapi import ApiError, GhApi, RateLimited
from .pricing import sku_for_labels


def ts(s):
    if not s:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def billed_minutes(seconds: float) -> int:
    """GitHub rounds each job up to the next whole minute."""
    return math.ceil(seconds / 60) if seconds > 0 else 0


@dataclass
class Step:
    name: str
    conclusion: str | None
    started: datetime | None
    completed: datetime | None

    @property
    def seconds(self) -> float:
        if self.started and self.completed:
            return max(0.0, (self.completed - self.started).total_seconds())
        return 0.0


@dataclass
class Job:
    id: int
    run_id: int
    attempt: int
    name: str
    conclusion: str | None
    started: datetime | None
    completed: datetime | None
    labels: list
    steps: list = field(default_factory=list)
    ran: bool = True   # False when no runner was ever assigned (queued, then cancelled): GitHub does not bill that

    @property
    def seconds(self) -> float:
        if self.started and self.completed:
            return max(0.0, (self.completed - self.started).total_seconds())
        return 0.0

    @property
    def minutes(self) -> int:
        return 0 if (self.conclusion == "skipped" or not self.ran) else billed_minutes(self.seconds)

    @property
    def sku(self) -> str:
        return sku_for_labels(self.labels)

    @property
    def base_name(self) -> str:
        """Job name without the matrix suffix, e.g. 'test (ubuntu, 3.12)' -> 'test'."""
        return self.name.split(" (")[0]


@dataclass
class Run:
    id: int
    workflow_id: int
    name: str
    path: str
    event: str
    branch: str
    sha: str
    attempt: int
    created: datetime
    updated: datetime
    conclusion: str | None
    pr: int | None
    jobs: list = field(default_factory=list)

    @property
    def minutes(self) -> int:
        return sum(j.minutes for j in self.jobs)


@dataclass
class Data:
    repo: str
    days: int
    default_branch: str = "main"
    private: bool = False
    runs: list = field(default_factory=list)
    caches: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    runs_seen: int = 0


def parse_run(r: dict) -> Run:
    prs = r.get("pull_requests") or []
    return Run(
        id=r["id"], workflow_id=r["workflow_id"], name=r.get("name") or r.get("display_title") or "",
        path=(r.get("path") or "").split("@")[0], event=r["event"], branch=r.get("head_branch") or "",
        sha=r["head_sha"], attempt=r.get("run_attempt") or 1,
        created=ts(r.get("run_started_at") or r["created_at"]), updated=ts(r["updated_at"]),
        conclusion=r.get("conclusion"), pr=prs[0]["number"] if prs else None,
    )


def parse_job(j: dict, run_id: int) -> Job:
    steps = [Step(s["name"], s.get("conclusion"), ts(s.get("started_at")), ts(s.get("completed_at")))
             for s in j.get("steps") or []]
    return Job(id=j["id"], run_id=run_id, attempt=j.get("run_attempt") or 1, name=j["name"],
               conclusion=j.get("conclusion"), started=ts(j.get("started_at")),
               completed=ts(j.get("completed_at")), labels=j.get("labels") or [], steps=steps,
               ran=bool(j.get("runner_name")) or bool(steps))


def collect(api: GhApi, repo: str, days: int = 30, max_runs: int = 300, progress=None,
            now: datetime | None = None) -> Data:
    say = progress or (lambda m: None)
    now = now or datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%d")
    data = Data(repo=repo, days=days)

    info = api.get(f"repos/{repo}", ttl=3600)
    data.default_branch = info.get("default_branch", "main")
    data.private = bool(info.get("private"))

    say(f"Listing completed runs since {since} ...")
    raw_runs = api.pages(f"repos/{repo}/actions/runs", "workflow_runs",
                         {"created": f">={since}", "status": "completed"}, ttl=3600, limit=max_runs)
    data.runs_seen = len(raw_runs)
    runs = [parse_run(r) for r in raw_runs]

    for i, run in enumerate(runs, 1):
        if i % 25 == 0:
            say(f"  jobs {i}/{len(runs)}")
        try:
            res = api.get(f"repos/{repo}/actions/runs/{run.id}/jobs", {"filter": "all", "per_page": 100})
        except RateLimited:
            data.warnings.append(f"Rate limit reached: analysed {i - 1} of {len(runs)} runs.")
            runs = runs[: i - 1]
            break
        except ApiError as e:
            data.warnings.append(f"Skipped run {run.id}: jobs unavailable ({e.status}).")
            continue
        run.jobs = [parse_job(j, run.id) for j in res.get("jobs", [])]
    data.runs = [r for r in runs if r.jobs]

    try:
        raw = api.pages(f"repos/{repo}/actions/caches", "actions_caches", ttl=3600, limit=500)
        cutoff = now - timedelta(days=days)
        data.caches = [c for c in raw if ts(c["created_at"]) >= cutoff]
    except ApiError as e:
        data.warnings.append(f"Cache list unavailable ({e.status}); cache-churn check skipped.")
    return data


class Context:
    """Lazy lookups the detectors need beyond the base run/job data."""

    def __init__(self, api: GhApi, data: Data, max_commit_lookups: int = 120):
        self.api, self.data = api, data
        self.max_commit_lookups = max_commit_lookups
        self.lookups = 0
        self._wf: dict = {}
        self._files: dict = {}

    def workflow_text(self, path: str) -> str | None:
        if path in self._wf:
            return self._wf[path]
        runs = [r for r in self.data.runs if r.path == path]
        text = None
        if runs:
            sha = max(runs, key=lambda r: r.created).sha
            try:
                text = self.api.get(f"repos/{self.data.repo}/contents/{path}", {"ref": sha}, raw=True)
            except ApiError:
                text = None
        self._wf[path] = text
        return text

    def changed_files(self, run: Run) -> list | None:
        """Files changed by the push / PR behind ``run`` (None when unknown or over budget)."""
        if run.id in self._files:
            return self._files[run.id]
        files = None
        if self.lookups < self.max_commit_lookups:
            self.lookups += 1
            try:
                if run.event in ("pull_request", "pull_request_target") and run.pr:
                    res = self.api.get(f"repos/{self.data.repo}/pulls/{run.pr}/files", {"per_page": 100})
                    files = [f["filename"] for f in res or []]
                elif run.event == "push":
                    res = self.api.get(f"repos/{self.data.repo}/commits/{run.sha}")
                    files = [f["filename"] for f in res.get("files", [])]
            except ApiError:
                files = None
        self._files[run.id] = files
        return files


def median(xs, default=0.0):
    return statistics.median(xs) if xs else default
