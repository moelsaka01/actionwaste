"""Terminal, Markdown and JSON output."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from .collect import Data
from .pricing import SELF_HOSTED_LABEL, Pricing, os_family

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


def _fmt_min(m: float) -> str:
    return f"{m:,.0f}" if abs(m - round(m)) < 0.05 else f"{m:,.1f}"


def runner_breakdown(f, pricing: Pricing):
    """Per runner type: minutes and estimated cost, largest cost first (self-hosted last)."""
    per: dict = {}
    for sku, m in f.sku_minutes.items():
        o = os_family(sku)
        row = per.setdefault(o, {"os": o, "minutes": 0.0, "cost_usd_estimate": 0.0})
        row["minutes"] += m
        row["cost_usd_estimate"] += pricing.cost({sku: m})
    rows = [{"os": r["os"], "minutes": round(r["minutes"], 1), "cost_usd_estimate": round(r["cost_usd_estimate"], 2)}
            for r in per.values()]
    return sorted(rows, key=lambda r: (r["os"] == SELF_HOSTED_LABEL, -r["cost_usd_estimate"], -r["minutes"]))


def runner_text(f, pricing: Pricing) -> str:
    """'Linux', or 'macOS 30 min, Linux 12 min' when a finding spans several runner types."""
    rows = runner_breakdown(f, pricing)
    if not rows:
        return "unknown"
    if len(rows) == 1:
        return rows[0]["os"]
    return ", ".join(f"{r['os']} {_fmt_min(r['minutes'])} min" for r in rows)


def cost_text(f, pricing: Pricing) -> str:
    c = _money(pricing.cost(f.sku_minutes))
    from .detectors import is_self_hosted_only
    return f"{c} (not billed)" if is_self_hosted_only(f) else c


def ranking_note(sort: str) -> str:
    if sort == "minutes":
        return "Findings are ranked by minutes saved (observed before estimated)."
    return ("Findings are ranked by estimated cost, highest first, using each runner type's rate "
            "(observed before estimated). Self-hosted findings are not billed, so they come last, ranked by minutes.")


PUBLIC_NOTE = ("This is a public repository: standard hosted runners are free for it. Dollar figures show what the same "
               "usage would cost on a private repository.")


def finding_dict(f, pricing):
    return {
        "kind": f.kind, "title": f.title, "workflow": f.workflow, "category": f.category,
        "heuristic": f.heuristic, "confidence": f.confidence,
        "minutes_saved": f.minutes, "cost_usd_estimate": round(pricing.cost(f.sku_minutes), 2),
        "runner_os": runner_text(f, pricing), "runner_breakdown": runner_breakdown(f, pricing),
        "suggestion": f.suggestion, "investigate": f.investigate, "occurrences": f.count, "evidence": f.evidence, "explanation": f.explanation, "fix_yaml": f.fix_yaml,
    }


def total_minutes_run(data: Data) -> int:
    return sum(r.minutes for r in data.runs)


def to_json(data, findings, pricing, sort: str = "cost") -> str:
    t = totals(findings, pricing)
    return json.dumps({
        "repo": data.repo, "days": data.days, "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "private_repo": data.private, "sort": sort, "ranking": ranking_note(sort), "runs_analysed": len(data.runs), "total_billable_minutes": total_minutes_run(data),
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


def to_markdown(data, findings, pricing, sort: str = "cost") -> str:
    t = totals(findings, pricing)
    total = total_minutes_run(data)
    L = [f"# actionwaste report: {data.repo}", "",
         f"Last {data.days} days, {len(data.runs)} completed runs analysed ({total:,} billable minutes). "
         f"Generated {datetime.now(timezone.utc):%Y-%m-%d}.", ""]
    if not data.private:
        L += [f"> {PUBLIC_NOTE}", ""]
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
    L += [ranking_note(sort), ""]
    L += ["| # | Fix | Runner | Saves (min) | Est. cost | Type |", "|---|---|---|---:|---:|---|"]
    for i, f in enumerate(findings, 1):
        L.append(f"| {i} | {f.title} | {runner_text(f, pricing)} | {f.minutes:,} | {cost_text(f, pricing)} | {_tag(f)} |")
    L.append("")
    for i, f in enumerate(findings, 1):
        L += [f"## {i}. {f.title}", "",
              f"**Saves about {f.minutes:,} min ({cost_text(f, pricing)} est.)** over this window. "
              f"Runner: {runner_text(f, pricing)}. Type: {_tag(f)}. Workflow: `{f.workflow}`", ""]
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


def to_terminal(data, findings, pricing, sort: str = "cost") -> str:
    t = totals(findings, pricing)
    o, e = t["observed"], t["estimated"]
    total = total_minutes_run(data)
    L = [f"actionwaste: {data.repo}  (last {data.days} days, {len(data.runs)} runs, {total:,} billable min)", ""]
    if not data.private:
        L.append(f"note: {PUBLIC_NOTE}")
    for w in data.warnings:
        L.append(f"warning: {w}")
    for n in data.notes:
        L.append(f"note: {n}")
    if len(findings) > 1:
        L.append(f"note: {ranking_note(sort)}")
    L += [f"Observed waste : {o['minutes']:>8,} min  {_money(o['cost_usd_estimate'])} (estimate)",
          f"Est. potential : {e['minutes']:>8,} min  {_money(e['cost_usd_estimate'])} (estimate, assumption-based)", ""]
    if not findings:
        L.append("No waste patterns found.")
    for i, f in enumerate(findings, 1):
        L.append(f"{i}. {f.title}  [{_tag(f)}]")
        L.append(f"   saves ~{f.minutes:,} min ({cost_text(f, pricing)} est.) on {runner_text(f, pricing)}  in {f.workflow}")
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
