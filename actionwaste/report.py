"""Terminal, Markdown and JSON output."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from .collect import Data
from .pricing import Pricing

DISCLAIMER = ("All dollar figures are ESTIMATES at GitHub's published per-minute rates for hosted runners "
              "(each job rounded up to whole minutes). Savings marked 'estimated' rest on stated assumptions.")


def totals(findings, pricing: Pricing):
    """Union of overlapping findings by unit key, split into observed and estimated."""
    res = {}
    for cat in ("observed", "estimated"):
        merged: dict = {}
        for f in findings:
            if f.category != cat:
                continue
            for k, (m, sku) in f.units.items():
                if k not in merged or m > merged[k][0]:
                    merged[k] = (m, sku)
        per_sku: dict = {}
        for m, sku in merged.values():
            per_sku[sku] = per_sku.get(sku, 0) + m
        res[cat] = {"minutes": round(sum(per_sku.values()), 1), "cost_usd_estimate": round(pricing.cost(per_sku), 2)}
    return res


def finding_dict(f, pricing):
    return {
        "kind": f.kind, "title": f.title, "workflow": f.workflow, "category": f.category,
        "heuristic": f.heuristic, "confidence": f.confidence,
        "minutes_saved": f.minutes, "cost_usd_estimate": round(pricing.cost(f.sku_minutes), 2),
        "suggestion": f.suggestion, "investigate": f.investigate, "occurrences": f.count, "evidence": f.evidence, "explanation": f.explanation, "fix_yaml": f.fix_yaml,
    }


def total_minutes_run(data: Data) -> int:
    return sum(r.minutes for r in data.runs)


def to_json(data, findings, pricing) -> str:
    t = totals(findings, pricing)
    return json.dumps({
        "repo": data.repo, "days": data.days, "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "private_repo": data.private, "runs_analysed": len(data.runs), "total_billable_minutes": total_minutes_run(data),
        "pricing_source": pricing.source, "disclaimer": DISCLAIMER, "warnings": data.warnings, "notes": data.notes,
        "totals": t, "findings": [finding_dict(f, pricing) for f in findings],
    }, indent=2)


def _money(x):
    return f"~${x:,.2f}"


def _tag(f):
    bits = [f.category]
    if f.heuristic:
        bits.append(f"HEURISTIC, confidence {f.confidence}")
    elif f.category == "estimated":
        bits.append(f"confidence {f.confidence}")
    if f.investigate:
        bits.append("investigate, no fix suggested")
    if f.suggestion:
        bits.append("suggestion, review before applying")
    return ", ".join(bits)


def to_markdown(data, findings, pricing) -> str:
    t = totals(findings, pricing)
    total = total_minutes_run(data)
    L = [f"# actionwaste report: {data.repo}", "",
         f"Last {data.days} days, {len(data.runs)} completed runs analysed ({total:,} billable minutes). "
         f"Generated {datetime.now(timezone.utc):%Y-%m-%d}.", ""]
    if not data.private:
        L += ["> This is a public repository: standard hosted runners are free for it. Dollar figures show what the same "
              "usage would cost on a private repository.", ""]
    L += [f"> {DISCLAIMER}", f"> Rates source: {pricing.source}.", ""]
    for w in data.warnings:
        L.append(f"> Warning: {w}")
    for n in data.notes:
        L.append(f"> Note: {n}")
    if data.warnings or data.notes:
        L.append("")
    o, e = t["observed"], t["estimated"]
    L += ["## What you can save", "",
          f"- **Observed waste:** {o['minutes']:,} min ({_money(o['cost_usd_estimate'])} est.), "
          f"{o['minutes'] / total * 100 if total else 0:.1f}% of analysed minutes",
          f"- **Estimated further savings (assumption-based):** {e['minutes']:,} min ({_money(e['cost_usd_estimate'])} est.)", ""]
    if not findings:
        L += ["No waste patterns found in this window.", ""]
        return "\n".join(L)
    L += ["| # | Fix | Saves (min) | Est. cost | Type |", "|---|---|---:|---:|---|"]
    for i, f in enumerate(findings, 1):
        L.append(f"| {i} | {f.title} | {f.minutes:,} | {_money(pricing.cost(f.sku_minutes))} | {_tag(f)} |")
    L.append("")
    for i, f in enumerate(findings, 1):
        L += [f"## {i}. {f.title}", "",
              f"**Saves about {f.minutes:,} min ({_money(pricing.cost(f.sku_minutes))} est.)** over this window. "
              f"Type: {_tag(f)}. Workflow: `{f.workflow}`", ""]
        if f.heuristic:
            L += [f"> **Heuristic finding, confidence {f.confidence}.** Review before applying.", ""]
        if f.suggestion:
            L += ["> **Suggestion, review before applying.** This check's measured precision is below our bar or not yet measured (see examples/PRECISION.md).", ""]
        if f.fix_yaml.strip():
            L += ["Paste this:", "", "```yaml", f.fix_yaml.rstrip(), "```", ""]
        else:
            L += ["**No fix suggested: investigate.**", ""]
        L += [f.explanation, ""]
        if f.evidence:
            L += ["Evidence:"] + [f"- {x}" for x in f.evidence] + [""]
    L += ["---", "Generated by actionwaste. Savings counts are calculated from past runs and are not guarantees.", ""]
    return "\n".join(L)


def to_terminal(data, findings, pricing) -> str:
    t = totals(findings, pricing)
    o, e = t["observed"], t["estimated"]
    total = total_minutes_run(data)
    L = [f"actionwaste: {data.repo}  (last {data.days} days, {len(data.runs)} runs, {total:,} billable min)", ""]
    for w in data.warnings:
        L.append(f"warning: {w}")
    for n in data.notes:
        L.append(f"note: {n}")
    L += [f"Observed waste : {o['minutes']:>8,} min  {_money(o['cost_usd_estimate'])} (estimate)",
          f"Est. potential : {e['minutes']:>8,} min  {_money(e['cost_usd_estimate'])} (estimate, assumption-based)", ""]
    if not findings:
        L.append("No waste patterns found.")
    for i, f in enumerate(findings, 1):
        L.append(f"{i}. {f.title}  [{_tag(f)}]")
        L.append(f"   saves ~{f.minutes:,} min ({_money(pricing.cost(f.sku_minutes))} est.)  in {f.workflow}")
        for ev in f.evidence[:1]:
            L.append(f"   {ev}")
        if f.fix_yaml.strip():
            L.append("   fix:")
            L += ["     " + ln for ln in f.fix_yaml.rstrip().splitlines()[:12]]
        else:
            L.append("   fix: none, investigate (see the Markdown report)")
        L.append("")
    L.append("Costs are estimates at GitHub's published hosted-runner rates. Full YAML + evidence: use --out for the Markdown report.")
    return "\n".join(L)
