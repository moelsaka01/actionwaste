"""Round-2 precision: per-detector rates with 95% Wilson intervals, from scripts/precision_verdicts2.json."""
import json, math
from collections import defaultdict

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

d = json.load(open("scripts/precision_sample2.json")); sample = d["sample"]; pool = d["pool_sizes"]
v = json.load(open("scripts/precision_verdicts2.json"))
t = defaultdict(lambda: {"n": 0, "real": 0, "intentional": 0, "false positive": 0})
for i, s in enumerate(sample, 1):
    r = t[s["kind"]]; r["n"] += 1; r[v[str(i)]["verdict"]] += 1
tot = {"n": 0, "real": 0, "intentional": 0, "false positive": 0}
rows, out = [], {}
for k in ("duplicate", "superseded", "flaky", "paths", "no-cache", "cache-miss"):
    r = t[k]; lo, hi = wilson(r["real"], r["n"]); olo, ohi = wilson(r["real"] + r["intentional"], r["n"])
    for x in tot: tot[x] += r[x]
    out[k] = dict(r, precision=r["real"] / r["n"], lo=lo, hi=hi, obs_correct=(r["real"] + r["intentional"]) / r["n"], pool=pool[k])
lo, hi = wilson(tot["real"], tot["n"])
out["ALL"] = dict(tot, precision=tot["real"] / tot["n"], lo=lo, hi=hi, obs_correct=(tot["real"] + tot["intentional"]) / tot["n"])
frame = sum(pool.values())
out["weighted_all"] = sum(pool[k] * out[k]["precision"] for k in pool) / frame
default_on = [k for k in pool if k not in ("no-cache", "cache-miss")]
out["weighted_default_on"] = sum(pool[k] * out[k]["precision"] for k in default_on) / sum(pool[k] for k in default_on)
out["frame"] = frame
json.dump(out, open("scripts/precision2.json", "w"), indent=1)
for k, r in out.items():
    if isinstance(r, dict):
        print(f"{k:11} n={r['n']:2} real={r['real']:2} int={r['intentional']} fp={r['false positive']:2}  precision={r['precision']*100:5.1f}%  95% CI {r['lo']*100:4.1f}-{r['hi']*100:5.1f}%  obs-correct={r['obs_correct']*100:5.1f}%")
print("weighted overall (frame %d): %.1f%%; default-on detectors only: %.1f%%" % (frame, out["weighted_all"] * 100, out["weighted_default_on"] * 100))
