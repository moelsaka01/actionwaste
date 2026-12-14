"""Run actionwaste over scripts/selected_repos.json (4 in parallel), one report dir per repo."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)

def one(item):
    name = item[0]
    d = out / name.replace("/", "__")
    if (d / "report.json").exists():
        return
    print("===", name, flush=True)
    subprocess.run([sys.executable, "-m", "actionwaste", name, "--days", "30", "--max-runs", "100",
                    "--max-commit-lookups", "60", "--max-wait", "4000", "--out", str(d)],
                   stdout=(out / (d.name + ".txt")).open("w", encoding="utf-8"), stderr=subprocess.STDOUT)
    print("done", name, flush=True)

with ThreadPoolExecutor(4) as ex:
    list(ex.map(one, json.load(open("scripts/selected_repos.json"))))
print("ALLDONE", flush=True)
