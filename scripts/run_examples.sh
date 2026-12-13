#!/bin/bash
for r in cli/cli pallets/flask django/django facebook/react vuejs/core astral-sh/ruff denoland/deno grafana/grafana; do
  d=examples/${r//\//__}
  echo "=== $r" 
  python -m actionwaste $r --days 30 --max-runs 250 --out $d > $d.txt 2>&1 || echo "FAILED $r"
  tail -n 3 $d.txt
done
echo ALLDONE
