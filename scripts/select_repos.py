"""Pick busy, mid-size public repos across languages (read-only GitHub API calls via gh)."""
import json, subprocess, sys
from datetime import datetime, timedelta, timezone

def gh(*a):
    p = subprocess.run(["gh", "api", *a], capture_output=True, text=True, encoding="utf-8")
    return json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else None

since = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d")
langs = ["python", "javascript", "typescript", "go", "rust", "java", "ruby", "c++", "php", "c#"]
per_lang, picked, skip = 4, [], {"vuejs/core", "cli/cli", "pallets/flask", "django/django", "facebook/react",
                                   "astral-sh/ruff", "denoland/deno", "grafana/grafana"}
for lang in langs:
    q = f"language:{lang} stars:50..5000 pushed:>{since} fork:false archived:false"
    res = gh("-X", "GET", "search/repositories", "-f", f"q={q}", "-f", "sort=updated", "-f", "per_page=40")
    got = 0
    for r in (res or {}).get("items", []):
        name = r["full_name"]
        if name in skip or name in [p[0] for p in picked]:
            continue
        runs = gh("-X", "GET", f"repos/{name}/actions/runs", "-f", "per_page=1", "-f", f"created=>={since}", "-f", "status=completed")
        n = (runs or {}).get("total_count", 0)
        if n >= 120:
            picked.append((name, lang, r["stargazers_count"], n)); got += 1
            print(name, lang, r["stargazers_count"], n, file=sys.stderr)
        if got >= per_lang:
            break
json.dump(picked, open("scripts/selected_repos.json", "w"), indent=1)
print(len(picked), "selected")
