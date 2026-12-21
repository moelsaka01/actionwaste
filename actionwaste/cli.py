from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from . import __version__
from .collect import Context, collect
from .detectors import run_all, skipped_note
from .ghapi import ApiError, GhApi
from .pricing import load_pricing
from .report import to_json, to_markdown, to_terminal


def build_parser():
    p = argparse.ArgumentParser(prog="actionwaste", description="Find wasted GitHub Actions minutes, with fixes.")
    p.add_argument("repo", help="owner/repo")
    p.add_argument("--days", type=int, default=30, help="look-back window (default 30)")
    p.add_argument("--max-runs", type=int, default=300, help="cap on completed runs analysed (default 300)")
    p.add_argument("--max-commit-lookups", type=int, default=120, help="cap on commit/PR file lookups for the paths check")
    p.add_argument("--max-wait", type=int, default=900, help="longest rate-limit wait in seconds before stopping with a partial result (default 900)")
    p.add_argument("--include-experimental", action="store_true",
                   help="also run checks whose measured precision is under 60%% (missing dependency cache, cache never read)")
    p.add_argument("--sort", choices=("cost", "minutes"), default="cost",
                   help="rank findings by estimated cost (default; uses per-OS rates, self-hosted last) or by minutes")
    p.add_argument("--json", action="store_true", help="print the report as JSON on stdout")
    p.add_argument("--out", metavar="DIR", help="write report.md and report.json into DIR")
    p.add_argument("--no-cache", action="store_true", help="do not use the on-disk API cache")
    p.add_argument("--cache-dir", help="override the cache directory")
    p.add_argument("--offline-pricing", action="store_true", help="use the pinned rate table instead of fetching GitHub's page")
    p.add_argument("--version", action="version", version=__version__)
    return p


def main(argv=None) -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    args = build_parser().parse_args(argv)
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
        print("error: repo must look like owner/repo", file=sys.stderr)
        return 2
    log = (lambda m: None) if args.json else (lambda m: print(m, file=sys.stderr))
    api = GhApi(cache_dir=Path(args.cache_dir) if args.cache_dir else None, use_cache=not args.no_cache, max_wait=args.max_wait, log=log)
    try:
        data = collect(api, args.repo, args.days, args.max_runs, progress=log)
        pricing = load_pricing(offline=args.offline_pricing)
        ctx = Context(api, data, args.max_commit_lookups)
        log("Analysing ...")
        note = skipped_note(args.include_experimental)
        if note:
            data.notes.append(note)
        findings = run_all(data, ctx, args.include_experimental, pricing, args.sort)
    except ApiError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "report.md").write_text(to_markdown(data, findings, pricing, args.sort), encoding="utf-8")
        (out / "report.json").write_text(to_json(data, findings, pricing, args.sort), encoding="utf-8")
        log(f"Wrote {out / 'report.md'} and {out / 'report.json'}")
    print(to_json(data, findings, pricing, args.sort) if args.json else to_terminal(data, findings, pricing, args.sort))
    return 0


if __name__ == "__main__":
    sys.exit(main())
