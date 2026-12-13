"""Replay/record helpers: tests never touch the network."""
import json
from pathlib import Path

from actionwaste.ghapi import ApiError, GhApi


def _k(path, params, raw):
    return json.dumps([path, sorted((params or {}).items()), bool(raw)])


class ReplayApi:
    def __init__(self, fixture):
        if not isinstance(fixture, dict):
            fixture = json.loads(Path(fixture).read_text(encoding="utf-8"))
        self.store = fixture
        self.calls = 0
        self.cache_hits = 0

    def get(self, path, params=None, ttl=None, raw=False):
        self.calls += 1
        v = self.store.get(_k(path, params, raw))
        if v is None:
            raise ApiError(404, f"not recorded: {path} {params}")
        return v["data"]

    pages = GhApi.pages


class RecordingApi(GhApi):
    """Wraps the real api and stores every response into ``self.store`` (a fixture)."""

    def __init__(self, **kw):
        kw.setdefault("use_cache", False)
        super().__init__(**kw)
        self.store = {}

    def get(self, path, params=None, ttl=None, raw=False):
        try:
            data = super().get(path, params, ttl, raw)
        except ApiError:
            raise
        self.store[_k(path, params, raw)] = {"data": data}
        return data
