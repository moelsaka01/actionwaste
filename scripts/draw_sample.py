"""Seeded, stratified sample of findings from examples/batch (allocation fixed in advance)."""
import glob, json, random
SEED = 20261214
ALLOC = {"slow-step": 3, "cache-miss": 3, "superseded": 4, "duplicate": 4, "paths": 4, "flaky": 4, "no-cache": 3}
pool = {k: [] for k in ALLOC}
for f in sorted(glob.glob("examples/batch/*/report.json")):
    d = json.load(open(f, encoding="utf-8"))
    for i, x in enumerate(d["findings"]):
        pool[x["kind"]].append({"repo": d["repo"], "index": i, "kind": x["kind"], "title": x["title"], "workflow": x["workflow"],
                                "minutes": x["minutes_saved"], "confidence": x["confidence"], "evidence": x["evidence"],
                                "occurrences": x["occurrences"]})
rng = random.Random(SEED)
sample = []
for k, n in ALLOC.items():
    sample += rng.sample(pool[k], min(n, len(pool[k])))
json.dump(sample, open("scripts/precision_sample.json", "w"), indent=1)
for n, s in enumerate(sample, 1):
    print(n, s["kind"], s["repo"], "|", s["title"][:70], "|", s["minutes"])
