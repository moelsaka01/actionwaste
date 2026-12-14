"""Read-only fact dump for the round-2 hand check. Prints raw run/job/workflow facts; judges nothing."""
import json, re, sys
from collections import defaultdict
from datetime import datetime, timezone
from actionwaste import yamlscan as Y
from actionwaste.collect import Context, collect
from actionwaste.detectors import NON_CODE
from actionwaste.ghapi import GhApi

SAMPLE = json.load(open("scripts/precision_sample2.json"))["sample"]
api = GhApi(log=lambda m: None); _o = api.pages
api.pages = lambda p, k, params=None, ttl=3600, **kw: _o(p, k, params, ttl=None, **kw)   # reuse the batch's cached listings
NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)
cache = {}
def load(repo):
    if repo not in cache:
        d = collect(api, repo, 30, 100, now=NOW); cache[repo] = (d, Context(api, d, 60))
    return cache[repo]

def runline(r):
    print(f"  run {r.id} {r.event:12} br={r.branch[:26]:26} pr={r.pr} {r.created:%m-%d %H:%M}->{r.updated:%m-%d %H:%M} {r.conclusion} sha={r.sha[:7]}")
    for j in r.jobs:
        print(f"      job {j.name[:44]:44} {str(j.conclusion):9} {j.seconds/60:6.1f}m billed={j.minutes} att={j.attempt} ran={j.ran}")

def lines(txt, pat, n=2, cap=40):
    L = txt.splitlines(); out = []
    for i, l in enumerate(L):
        if re.search(pat, l, re.I):
            out.append(f"   {i+1:4}| " + "\n        | ".join(L[i:i + n]))
    print("\n".join(out[:cap]))

for n in map(int, sys.argv[1:]):
    s = SAMPLE[n - 1]; d, ctx = load(s["repo"]); k = s["kind"]
    print("=" * 110); print(n, k, s["repo"], "|", s["title"], "|", s["minutes"], s["confidence"])
    for e in s["evidence"][:3]: print("  EVID:", e[:260])
    wf = s["workflow"]; txt = ctx.workflow_text(wf) if wf.startswith(".github") else None
    ids = {int(x) for e in s["evidence"] for x in re.findall(r"#(\d+)", e)}
    if k in ("superseded", "duplicate"):
        for r in d.runs:
            if r.id in ids: runline(r)
        if txt:
            print("  ON:", " | ".join(l.strip() for l in Y.on_section(txt).splitlines()[:16]))
            lines(txt, r"concurrency|cancel-in-progress|github\.event_name|^\s+if:", 1, 8)
    elif k == "flaky":
        job = re.search(r"Flaky job '(.+)'", s["title"]).group(1)
        by = defaultdict(list)
        for r in d.runs:
            for j in r.jobs:
                if j.name == job and j.conclusion in ("failure", "success"): by[(r.path, r.sha)].append((r, j))
        for (path, sha), items in by.items():
            if any(j.conclusion == "failure" for _, j in items) and any(j.conclusion == "success" for _, j in items):
                for r, j in sorted(items, key=lambda t: (t[0].id, t[1].attempt)):
                    fs = [st.name for st in j.steps if st.conclusion == "failure"]
                    print(f"  {path.split('/')[-1]} sha={sha[:7]} run={r.id} {r.event} br={r.branch[:20]} att={j.attempt} {j.conclusion} {j.seconds/60:.1f}m failed={fs} t={j.started:%m-%d %H:%M}")
    elif k == "paths":
        if txt:
            print("  ON:", " | ".join(l.strip() for l in Y.on_section(txt).splitlines()[:14]))
            print("  docs refs in workflow:", bool(re.search(r"docs?/|\.md\b|mkdocs|sphinx|docusaurus|markdownlint|vale", txt, re.I)))
        c = 0
        for r in d.runs:
            if r.path == wf and r.event in ("push", "pull_request"):
                f = ctx.changed_files(r)
                if f and all(NON_CODE.search(a) for a in f):
                    print(f"  run {r.id} {r.event} br={r.branch[:20]} {r.conclusion} min={r.minutes} files={f[:6]}"); c += 1
                    if c >= 4: break
    elif k == "no-cache":
        if txt:
            lines(txt, r"setup-(node|python|java|dotnet|go|ruby|uv)|actions/cache|cache:|cache-|bundler-cache|enable-cache|npm (ci|install)|yarn|pnpm (install|i)\b|pip3? install|poetry|bundle install|composer|mvn|gradle|cargo|go mod", 3, 14)
        print("  EVID-full:", s["evidence"][0][:300])
    elif k == "cache-miss":
        prefix = re.search(r"\(cache key: (.+)\)", wf).group(1)
        rows = [c for c in d.caches if c["key"].startswith(prefix[:20])]
        print(f"  caches with prefix {prefix[:30]!r}: {len(rows)}")
        for c in rows[:5]: print("   ", c["key"][:70], c["created_at"][5:16], "->", c["last_accessed_at"][5:16])
        # which workflow files mention this key family
        for p in sorted({r.path for r in d.runs}):
            t = ctx.workflow_text(p) or ""
            if prefix.split("-")[0] in t and "cache" in t.lower():
                print("  mentioned in", p); lines(t, re.escape(prefix.split('-')[0]) + r"|actions/cache", 3, 6); break
