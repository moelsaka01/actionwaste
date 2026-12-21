"""Per-minute runner rates, read from GitHub's published pricing page at run time.

If the page cannot be fetched or parsed we fall back to a pinned table (read from the
same page on 2026-12-14) and say so. All dollar figures are estimates either way.
"""
from __future__ import annotations

import html
import json
import re
import time
import urllib.request
from pathlib import Path

PRICING_URL = "https://docs.github.com/en/billing/reference/actions-runner-pricing"

# SKU -> USD per minute. Pinned fallback (from the page above, 2026-12-14).
FALLBACK_RATES = {
    "actions_linux_slim": 0.002,
    "actions_linux": 0.006,
    "actions_linux_arm": 0.005,
    "actions_windows": 0.010,
    "actions_windows_arm": 0.010,
    "actions_macos": 0.062,
    "macos_l": 0.077,
    "macos_xl": 0.102,
}


class Pricing:
    def __init__(self, rates: dict[str, float], source: str):
        self.rates, self.source = rates, source

    @property
    def live(self) -> bool:
        return self.source.startswith("live")

    def rate(self, sku: str) -> float:
        return self.rates.get(sku, self.rates.get("actions_linux", 0.006))

    def cost(self, minutes_by_sku: dict[str, float]) -> float:
        return sum(self.rate(s) * m for s, m in minutes_by_sku.items() if s != "self_hosted")


def parse_pricing_html(text: str) -> dict[str, float]:
    """Extract ``sku -> rate`` pairs from table rows: label | `sku` | $rate."""
    rates: dict[str, float] = {}
    for row in re.findall(r"<tr\b.*?</tr>", text, flags=re.S | re.I):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<t[dh]\b.*?</t[dh]>", row, flags=re.S | re.I)]
        if len(cells) < 3:
            continue
        sku, rate = cells[1], cells[2]
        m = re.fullmatch(r"\$\s*([0-9]+(?:\.[0-9]+)?)", rate)
        if m and re.fullmatch(r"[a-z0-9_]+", sku):
            rates[sku] = float(m.group(1))
    # also accept markdown pipe tables (what some mirrors serve)
    for line in text.splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3:
            m = re.fullmatch(r"\$\s*([0-9]+(?:\.[0-9]+)?)", cells[2])
            if m and re.fullmatch(r"[a-z0-9_]+", cells[1]):
                rates[cells[1]] = float(m.group(1))
    return rates


def load_pricing(offline: bool = False, cache_file: Path | None = None, fetch=None) -> Pricing:
    if offline:
        return Pricing(dict(FALLBACK_RATES), "pinned fallback (--offline-pricing)")
    cache_file = cache_file or (Path.home() / ".cache" / "actionwaste_pricing.json")
    try:
        if cache_file.exists():
            c = json.loads(cache_file.read_text(encoding="utf-8"))
            if time.time() - c["t"] < 86400:
                return Pricing(c["rates"], f"live from {PRICING_URL} (cached today)")
    except (OSError, ValueError, KeyError):
        pass
    try:
        if fetch is None:
            req = urllib.request.Request(PRICING_URL, headers={"User-Agent": "actionwaste"})
            fetch = lambda: urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
        rates = {}
        for attempt in range(3):
            try:
                rates = parse_pricing_html(fetch())
                break
            except Exception:
                time.sleep(1 + attempt)
        if "actions_linux" in rates and "actions_windows" in rates and "actions_macos" in rates:
            merged = dict(FALLBACK_RATES, **rates)
            try:
                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(json.dumps({"t": time.time(), "rates": merged}), encoding="utf-8")
            except OSError:
                pass
            return Pricing(merged, f"live from {PRICING_URL}")
    except Exception:
        pass
    return Pricing(dict(FALLBACK_RATES), "pinned fallback (pricing page unavailable or unparseable)")


SELF_HOSTED_LABEL = "self-hosted (not billed)"


def os_family(sku: str) -> str:
    """Human label for the runner type behind a billing SKU."""
    if sku == "self_hosted":
        return SELF_HOSTED_LABEL
    if sku.startswith("actions_windows"):
        return "Windows"
    if sku.startswith("macos") or sku.startswith("actions_macos"):
        return "macOS"
    return "Linux"


def sku_for_labels(labels: list[str]) -> str:
    """Map a job's runner labels to a billing SKU. Self-hosted runners are not billed."""
    ls = [l.lower() for l in labels or []]
    if "self-hosted" in ls:
        return "self_hosted"
    joined = " ".join(ls)
    arm = "arm" in joined
    if "macos" in joined or "mac" in joined:
        if "xlarge" in joined:
            return "macos_xl"
        if "large" in joined:
            return "macos_l"
        return "actions_macos"
    if "windows" in joined:
        return "actions_windows_arm" if arm else "actions_windows"
    return "actions_linux_arm" if arm else "actions_linux"
