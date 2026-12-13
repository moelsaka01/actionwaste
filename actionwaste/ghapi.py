"""Thin, cached, rate-limit-aware wrapper around ``gh api``.

Authentication is entirely delegated to the ``gh`` CLI. This module never reads,
prints or stores a token: it only runs ``gh api <path>`` and parses the output.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


class ApiError(Exception):
    def __init__(self, status: int | None, message: str):
        super().__init__(message)
        self.status = status


class RateLimited(ApiError):
    pass


def default_cache_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return Path(base) / "actionwaste" / "cache"


class GhApi:
    """Reads GitHub REST endpoints via ``gh api`` with an on-disk cache."""

    def __init__(self, cache_dir: Path | None = None, use_cache: bool = True,
                 max_wait: int = 900, log=None):
        self.cache_dir = Path(cache_dir) if cache_dir else default_cache_dir()
        self.use_cache = use_cache
        self.max_wait = max_wait
        self.calls = 0
        self.cache_hits = 0
        self._log = log or (lambda m: print(m, file=sys.stderr))
        if use_cache:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    # -- cache -------------------------------------------------------------
    def _key(self, path, params, raw):
        blob = json.dumps([path, sorted((params or {}).items()), raw])
        return self.cache_dir / (hashlib.sha1(blob.encode()).hexdigest() + ".json")

    def _cache_get(self, f: Path, ttl):
        if not (self.use_cache and f.exists()):
            return None
        try:
            entry = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if ttl is not None and time.time() - entry["t"] > ttl:
            return None
        return entry

    def _cache_put(self, f: Path, entry: dict):
        if self.use_cache:
            entry["t"] = time.time()
            try:
                f.write_text(json.dumps(entry), encoding="utf-8")
            except OSError:
                pass

    # -- calls -------------------------------------------------------------
    def get(self, path: str, params: dict | None = None, ttl: int | None = None, raw: bool = False):
        """GET ``path``. ``ttl`` seconds of cache freshness; None means cache forever.
        With ``raw`` the response body is returned as text (used for file contents)."""
        f = self._key(path, params, raw)
        hit = self._cache_get(f, ttl)
        if hit is not None:
            self.cache_hits += 1
            if "err" in hit:
                raise ApiError(hit["err"], f"cached error {hit['err']} for {path}")
            return hit["data"]
        try:
            out = self._run(path, params, raw)
        except ApiError as e:
            if e.status in (404, 410, 403) and not isinstance(e, RateLimited):
                self._cache_put(f, {"err": e.status})
            raise
        data = out if raw else (json.loads(out) if out.strip() else None)
        self._cache_put(f, {"data": data})
        return data

    def pages(self, path: str, key: str, params: dict | None = None, ttl: int | None = 3600,
              limit: int = 1000, per_page: int = 100):
        """Collect up to ``limit`` items from a paginated endpoint whose items live under ``key``."""
        items, page = [], 1
        while len(items) < limit:
            p = dict(params or {}, per_page=per_page, page=page)
            data = self.get(path, p, ttl=ttl)
            batch = data.get(key, []) if isinstance(data, dict) else (data or [])
            items.extend(batch)
            if len(batch) < per_page or page >= 10:
                break
            page += 1
        return items[:limit]

    def _args(self, path, params, raw):
        args = ["gh", "api", "-X", "GET", path]
        for k, v in (params or {}).items():
            args += ["-f", f"{k}={v}"]
        if raw:
            args += ["-H", "Accept: application/vnd.github.raw+json"]
        return args

    def _run(self, path, params, raw, attempt=0):
        self.calls += 1
        if self.calls % 150 == 0:
            self._check_quota()
        try:
            p = subprocess.run(self._args(path, params, raw), capture_output=True,
                               text=True, encoding="utf-8", errors="replace")
        except FileNotFoundError:
            raise ApiError(None, "The GitHub CLI (`gh`) was not found on PATH. Install it and run `gh auth login`.")
        if p.returncode == 0:
            return p.stdout
        err = (p.stderr or "") + (p.stdout or "")
        m = re.search(r"HTTP (\d{3})", err)
        status = int(m.group(1)) if m else None
        low = err.lower()
        if "rate limit" in low or (status == 403 and "secondary" in low):
            if attempt < 3 and self._wait_for_reset():
                return self._run(path, params, raw, attempt + 1)
            raise RateLimited(status, "GitHub API rate limit reached and the wait would be too long.")
        if status is None and ("auth login" in low or "not logged" in low):
            raise ApiError(None, "gh is not logged in. Run `gh auth login`.")
        raise ApiError(status, err.strip().splitlines()[0] if err.strip() else "gh api failed")

    # -- rate limits -------------------------------------------------------
    def rate_limit(self) -> dict:
        out = subprocess.run(["gh", "api", "rate_limit"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace")
        try:
            return json.loads(out.stdout)["resources"]["core"]
        except (ValueError, KeyError):
            return {}

    def _check_quota(self):
        core = self.rate_limit()
        if core and core.get("remaining", 1000) < 30:
            self._wait_for_reset(core)

    def _wait_for_reset(self, core: dict | None = None) -> bool:
        core = core or self.rate_limit()
        reset = core.get("reset")
        wait = max(5, int(reset - time.time()) + 3) if reset else 60
        if wait > self.max_wait:
            return False
        self._log(f"  rate limit reached; waiting {wait}s for reset...")
        time.sleep(wait)
        return True
