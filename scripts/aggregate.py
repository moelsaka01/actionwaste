"""Aggregate stats over examples/batch and survival of the hand-checked sample after fixes."""
import glob, json, statistics
from collections import Counter

reports = {}
for f in sorted(glob.glob("examples/batch/*/report.json")):
    d = json.load(open(f, encoding="utf-8")); reports[d["repo"]] = d
n = len(reports)
obs = {r: d["totals"]["observed"]["minutes"] for r, d in reports.items()}
tot = {r: d["total_billable_minutes"] for r, d in reports.items()}
share = {r: (obs[r] / tot[r] * 100 if tot[r] else 0) for r in reports}
any1 = [r for r in reports if obs[r] >= 1]
ge5 = [r for r in reports if share[r] >= 5]
kinds_repos, kinds_min = Counter(), Counter()
for r, d in reports.items():
    seen = set()
    for x in d["findings"]:
        if x["category"] == "observed":
            kinds_min[x["kind"]] += x["minutes_saved"]
            if x["minutes_saved"] >= 1: seen.add(x["kind"])
    for k in seen: kinds_repos[k] += 1
est = Counter(); est_repos = Counter()
for r, d in reports.items():
    s = {x["kind"] for x in d["findings"] if x["category"] == "estimated" and x["minutes_saved"] >= 1}
    for k in s: est_repos[k] += 1
out = {
    "repos": n, "repos_with_observed_waste": len(any1), "repos_with_5pct_or_more": len(ge5),
    "median_share_all": round(statistics.median(share.values()), 2),
    "median_share_among_repos_with_waste": round(statistics.median([share[r] for r in any1]), 2) if any1 else 0,
    "mean_share": round(statistics.mean(share.values()), 2),
    "total_minutes": sum(tot.values()), "total_observed": round(sum(obs.values()), 1),
    "pooled_share": round(sum(obs.values()) / sum(tot.values()) * 100, 2),
    "observed_by_kind_repos": dict(kinds_repos), "observed_by_kind_minutes": {k: round(v) for k, v in kinds_min.items()},
    "estimated_by_kind_repos": dict(est_repos),
    "languages": None,
}
# survival of the 25 hand-checked findings in the regenerated reports
verdicts = json.load(open("scripts/precision_verdicts.json"))
sample = json.load(open("scripts/precision_sample.json"))
surv = []
for i, s in enumerate(sample, 1):
    d = reports.get(s["repo"], {})
    still = any(x["kind"] == s["kind"] and x["title"] == s["title"] for x in d.get("findings", []))
    surv.append({"n": i, "kind": s["kind"], "repo": s["repo"], "verdict": verdicts[str(i)]["verdict"], "still_reported": still})
out["survival"] = surv
json.dump(out, open("scripts/aggregate.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "survival"}, indent=1))
for k in ("real", "false positive", "intentional"):
    rows = [s for s in surv if s["verdict"] == k]
    print(k, len(rows), "still reported after fixes:", sum(s["still_reported"] for s in rows), [s["n"] for s in rows if s["still_reported"]])
