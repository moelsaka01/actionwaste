"""Tiny line-based inspection of workflow YAML (stdlib only, no full YAML parser).

It only answers the few questions the detectors need, and errs on the side of
"don't know" so we don't suggest changes that are already present.
"""
from __future__ import annotations

import re


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def strip_comments(text: str) -> str:
    return "\n".join(re.sub(r"\s+#.*$", "", l) if not l.lstrip().startswith("#") else "" for l in text.splitlines())


def has_top_level(text: str, key: str) -> bool:
    return re.search(rf"^{re.escape(key)}\s*:", text, flags=re.M) is not None


def on_section(text: str) -> str:
    lines = strip_comments(text).splitlines()
    out, inside = [], False
    for l in lines:
        if re.match(r"^(on|'on'|\"on\")\s*:", l):
            inside = True
            out.append(l)
            continue
        if inside and l.strip() and _indent(l) == 0:
            break
        if inside:
            out.append(l)
    return "\n".join(out)


def triggers(text: str) -> set[str]:
    sec = on_section(text)
    return set(re.findall(r"\b(push|pull_request_target|pull_request|workflow_dispatch|schedule|workflow_call|merge_group)\b", sec))


def has_paths_filter(text: str) -> bool:
    return re.search(r"^\s+paths(-ignore)?\s*:", on_section(text), flags=re.M) is not None


def has_concurrency_cancel(text: str) -> bool:
    return re.search(r"cancel-in-progress\s*:", text) is not None


def uses_cache_anywhere(text: str) -> bool:
    return bool(re.search(
        r"actions/cache|rust-cache|setup-gradle|bundler-cache\s*:\s*true|enable-cache\s*:\s*true|"
        r"cache-from|gha-cache|actions/setup-[a-z]+@[^\n]*\n(?:[^\n]*\n){0,6}?\s*cache\s*:",
        text))


def steps(text: str) -> list[dict]:
    """Return step dicts: name, uses, run (first line), block (raw text)."""
    lines = strip_comments(text).splitlines()
    result, i = [], 0
    while i < len(lines):
        m = re.match(r"^(\s*)steps\s*:\s*$", lines[i])
        if not m:
            i += 1
            continue
        base = len(m.group(1))
        i += 1
        cur, dash = None, None
        while i < len(lines):
            l = lines[i]
            if l.strip() and _indent(l) <= base and not l.lstrip().startswith("-"):
                break
            if l.strip() and _indent(l) < base:
                break
            dm = re.match(r"^(\s*)-\s", l)
            if dm and (dash is None or len(dm.group(1)) == dash):
                dash = len(dm.group(1))
                cur = {"block": l}
                result.append(cur)
            elif cur is not None:
                cur["block"] += "\n" + l
            i += 1
    for s in result:
        b = s["block"]
        n = re.search(r"\bname\s*:\s*(.+)", b)
        u = re.search(r"\buses\s*:\s*([^\s#]+)", b)
        r = re.search(r"\brun\s*:\s*[|>]?[-+]?\s*(.*)", b)
        s["name"] = n.group(1).strip().strip("'\"") if n else None
        s["uses"] = u.group(1).strip() if u else None
        run_first = None
        if r:
            run_first = r.group(1).strip()
            if not run_first:
                after = b[r.end():].strip().splitlines()
                run_first = after[0].strip() if after else ""
        s["run"] = run_first
    return result


def api_step_name(step: dict) -> str | None:
    """Name GitHub's jobs API gives this step."""
    if step["name"]:
        return step["name"]
    if step["uses"]:
        return f"Run {step['uses']}"
    if step["run"]:
        return f"Run {step['run']}"
    return None


SETUP_CACHE_KEYS = {
    "actions/setup-node": "cache", "actions/setup-python": "cache", "actions/setup-java": "cache",
    "actions/setup-dotnet": "cache", "ruby/setup-ruby": "bundler-cache", "astral-sh/setup-uv": "enable-cache",
}

INSTALL_RE = re.compile(
    r"\b(npm (ci|install)|yarn( install)?|pnpm (install|i)|pip3? install|poetry install|pipenv install|"
    r"bundle install|composer install|mvn |gradle|\./gradlew|cargo (build|test|fetch)|go mod download)\b")

# installing a global tool (a CLI) has no lockfile to key a dependency cache on
GLOBAL_INSTALL_RE = re.compile(r"\b(npm|pnpm|yarn)\b[^\n|;&]*\s(-g|--global)\b|\bnpm\s+(-g|--global)\b|pip3? install\s+--user")


def is_dependency_install(run: str | None) -> bool:
    return bool(run and INSTALL_RE.search(run) and not GLOBAL_INSTALL_RE.search(run))
