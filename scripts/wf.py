"""Print workflow lines around a pattern: python scripts/wf.py owner/repo path pattern [context]"""
import re, sys
from datetime import datetime, timezone
from actionwaste.collect import Context, collect
from actionwaste.ghapi import GhApi
repo, path, pat = sys.argv[1:4]; ctxn = int(sys.argv[4]) if len(sys.argv) > 4 else 8
api = GhApi(log=lambda m: None); o = api.pages
api.pages = lambda p, k, params=None, ttl=3600, **kw: o(p, k, params, ttl=None, **kw)
d = collect(api, repo, 30, 100, now=datetime(2026, 12, 14, 12, tzinfo=timezone.utc))
t = Context(api, d).workflow_text(path) or ""
L = t.splitlines()
for i, l in enumerate(L):
    if re.search(pat, l, re.I):
        print(f"--- line {i+1}"); print("\n".join(f"{j+1:4}| {L[j]}" for j in range(max(0, i-2), min(len(L), i+ctxn))))
