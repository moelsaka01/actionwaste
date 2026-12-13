"""Record a small fixture from a real public repo:  python tests/record.py owner/repo out.json"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fakeapi import RecordingApi
from actionwaste.collect import Context, collect
from actionwaste.detectors import run_all

repo, out = sys.argv[1], sys.argv[2]
api = RecordingApi()
data = collect(api, repo, days=14, max_runs=int(sys.argv[3]) if len(sys.argv) > 3 else 25)
run_all(data, Context(api, data, 10))
Path(out).write_text(json.dumps(api.store), encoding="utf-8")
print(len(api.store), "responses recorded;", Path(out).stat().st_size // 1024, "KB")
