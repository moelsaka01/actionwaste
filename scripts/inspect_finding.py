"""Dump the raw run/job/workflow facts behind sampled findings, for hand verification."""
import json, re, sys
from datetime import datetime, timezone
from actionwaste.collect import Context, collect
from actionwaste.ghapi import GhApi

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
sample = json.load(open("scripts/precision_sample.json"))
api = GhApi(log=lambda m: None)
_orig = api.pages
api.pages = lambda path, key, params=None, ttl=3600, **kw: _orig(path, key, params, ttl=None, **kw)
cache = {}

def load(repo):
    if repo not in cache:
        d = collect(api, repo, 30, 100, now=NOW)
        cache[repo] = (d, Context(api, d, 60))
    return cache[repo]

def show_run(r):
    print(f"  run {r.id} {r.event:13} br={r.branch[:28]:28} pr={r.pr} {r.created:%m-%d %H:%M}->{r.updated:%H:%M} {r.conclusion} sha={r.sha[:7]}")
    for j in r.jobs:
        print(f"      job {j.name[:40]:40} {j.conclusion:9} {j.seconds/60:5.1f}m billed={j.minutes} att={j.attempt}")

for n in map(int, sys.argv[1:]):
    s = sample[n - 1]
    data, ctx = load(s["repo"])
    print("=" * 100); print(n, s["kind"], s["repo"], s["title"], s["minutes"], s["confidence"])
    for e in s["evidence"]: print("  EVID:", e[:200])
    ids = {int(x) for e in s["evidence"] for x in re.findall(r"#(\d+)", e)}
    for r in data.runs:
        if r.id in ids: show_run(r)
    txt = ctx.workflow_text(s["workflow"]) if s["workflow"].startswith(".github") else None
    if txt:
        lines = txt.splitlines()
        print("  --- workflow (first 45 lines of %d)" % len(lines)); print("\n".join("  | " + l for l in lines[:45]))
