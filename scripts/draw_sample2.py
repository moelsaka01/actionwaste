"""Round 2 precision sample: fresh seeded, stratified draw from the fixed batch (see examples/PRECISION.md, "Round 2 method")."""
import glob, json, random

SEED, TOTAL, BASE = 20261216, 40, 5
old = {(s["repo"], s["kind"], s["title"]) for s in json.load(open("scripts/precision_sample.json"))}
pool = {}
for f in sorted(glob.glob("examples/batch/*/report.json")):
    d = json.load(open(f, encoding="utf-8"))
    for i, x in enumerate(d["findings"]):
        if (d["repo"], x["kind"], x["title"]) in old:
            continue                                   # already hand-checked in round 1
        pool.setdefault(x["kind"], []).append({"repo": d["repo"], "index": i, "kind": x["kind"], "title": x["title"],
            "workflow": x["workflow"], "minutes": x["minutes_saved"], "confidence": x["confidence"],
            "evidence": x["evidence"], "occurrences": x["occurrences"], "category": x["category"]})

# allocation: BASE per detector (or its whole pool if smaller); leftover slots go round-robin, one at a time,
# to detectors with findings left, largest pool first, until TOTAL.
alloc = {k: min(BASE, len(v)) for k, v in pool.items()}
order = sorted(pool, key=lambda k: (-len(pool[k]), k))
while sum(alloc.values()) < min(TOTAL, sum(len(v) for v in pool.values())):
    moved = False
    for k in order:
        if sum(alloc.values()) >= TOTAL:
            break
        if alloc[k] < len(pool[k]):
            alloc[k] += 1; moved = True
    if not moved:
        break

rng = random.Random(SEED)
sample = []
for k in order:
    sample += rng.sample(pool[k], alloc[k])
json.dump({"seed": SEED, "pool_sizes": {k: len(v) for k, v in pool.items()}, "allocation": alloc, "sample": sample},
          open("scripts/precision_sample2.json", "w"), indent=1)
print("pool", {k: len(v) for k, v in pool.items()}); print("alloc", alloc, sum(alloc.values()))
for n, s in enumerate(sample, 1):
    print(n, s["kind"], s["repo"], "|", s["title"][:75], "|", s["minutes"])
