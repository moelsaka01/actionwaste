import json, sys
from pathlib import Path
rows = []
for f in Path(sys.argv[1]).glob("*/report.json"):
    d = json.loads(f.read_text(encoding="utf-8"))
    o = d["totals"]["observed"]
    kinds = {}
    for x in d["findings"]:
        if x["category"] == "observed":
            kinds[x["kind"]] = kinds.get(x["kind"], 0) + x["minutes_saved"]
    rows.append((o["minutes"], d["repo"], d["runs_analysed"], d["total_billable_minutes"], o["cost_usd_estimate"],
                 d["totals"]["estimated"]["minutes"], kinds, len(d["warnings"])))
rows.sort(reverse=True)
print(len(rows), "repos")
for r in rows[:12]:
    pct = r[0] / r[3] * 100 if r[3] else 0
    print(f"{r[1]:45} obs {r[0]:7.1f} min ({pct:4.1f}% of {r[3]:6,}) ${r[4]:6.2f} runs {r[2]:3} est {r[5]:6.1f} {r[6]} warn {r[7]}")
print("repos with zero observed:", sum(1 for r in rows if r[0] == 0))
