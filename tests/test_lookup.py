"""Lookup cache: keys, request expansion, freshness and the probe hook (no network)."""
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import lookup  # noqa: E402


@pytest.fixture
def cache(tmp_path, monkeypatch):
    monkeypatch.setattr(lookup, "ROOT", tmp_path / "lookup")
    monkeypatch.setattr(lookup, "INDEX", tmp_path / "lookup" / "index.json")
    return tmp_path / "lookup"


def test_expand_pages_and_titles():
    assert lookup.expand({"page": ["gift_of  Battle", "Mystic Clover"]}) == [{"page": "Gift of Battle"}, {"page": "Mystic Clover"}]


def test_expand_api_ids_per_id_and_dedupe():
    a = lookup.expand({"api": "/v2/items?ids=19976,19721", "ids": [19976, 24]})
    assert a == [{"api": "/v2/items", "id": "19976"}, {"api": "/v2/items", "id": "19721"}, {"api": "/v2/items", "id": "24"}]
    assert lookup.expand({"api": "v2/legendaryarmory/"}) == [{"api": "/v2/legendaryarmory"}]
    assert lookup.expand({"api": "/v2/items", "ids": [1]})[0] == {"api": "/v2/items", "id": "1"}
    # a unit survives a second expand (dispatch sends units; the runner expands again)
    for u in a + lookup.expand({"page": "x"}) + lookup.expand({"ask": "[[A]]"}) + lookup.expand({"wiki": {"action": "parse"}}):
        assert lookup.expand(u) == [u]
    assert lookup.expand({"api": "/v2/account/wallet?b=2&a=1"}) == [{"api": "/v2/account/wallet?a=1&b=2"}]


def test_wiki_ask_becomes_ask_key():
    u = lookup.expand({"wiki": {"action": "ask", "query": " [[A]] ", "format": "json"}})
    assert u == [{"ask": "[[A]]"}]
    assert lookup.key_of(u[0]) == "ask:[[A]]"
    w = lookup.expand({"wiki": {"prop": "x", "action": "parse"}})[0]
    assert lookup.key_of(w) == 'wiki:{"action": "parse", "prop": "x"}'


def test_store_classify_fresh_stale_missing(cache):
    idx = {}
    now = lookup.now_utc()
    lookup.store(idx, {"page": "A"}, {"content": "a"}, now - dt.timedelta(days=2), "wiki")
    lookup.store(idx, {"page": "B"}, {"content": "b"}, now - dt.timedelta(days=8), "wiki")
    lookup.save_index(idx)
    idx = lookup.load_index()
    fresh, stale, missing = lookup.classify([{"page": "A"}, {"page": "B"}, {"page": "C"}], idx, 7, now)
    assert fresh == [{"page": "A"}] and stale == [{"page": "B"}] and missing == [{"page": "C"}]
    assert lookup.read_entry("page:A")["reply"] == {"content": "a"}


def test_reindex_rebuilds(cache):
    idx = {}
    lookup.store(idx, {"ask": "[[X]]"}, {"query": {}}, lookup.now_utc(), "wiki")
    lookup.INDEX.parent.mkdir(parents=True, exist_ok=True)
    lookup.INDEX.write_text("{}")
    assert lookup.main(["reindex"]) == 0
    assert list(lookup.load_index()) == ["ask:[[X]]"]


def test_probe_hook_keeps_wiki_and_api_only(cache):
    assert lookup.store_probe_reply({"action": "ask", "query": "[[Y]]"}, {"query": {"results": {}}}) == 1
    assert lookup.store_probe_reply({"api": "/v2/items?ids=1,2"}, [{"id": 1, "name": "x"}]) == 2
    assert lookup.store_probe_reply({"download": "File:a.png"}, {"saved": "x"}) == 0
    assert lookup.store_probe_reply({"action": "ask", "query": "[[Z]]"}, {"_error": "503"}) == 0
    idx = lookup.load_index()
    assert set(idx) == {"ask:[[Y]]", "api:/v2/items:1", "api:/v2/items:2"}
    assert lookup.read_entry("api:/v2/items:2")["reply"]["_missing"] is True


def test_answer_from_cache_needs_no_job(cache, capsys, monkeypatch):
    idx = {}
    lookup.store(idx, {"page": "A"}, {"title": "A", "content": "hello"}, lookup.now_utc(), "wiki")
    lookup.save_index(idx)
    monkeypatch.setattr(lookup, "dispatch", lambda *a, **k: pytest.fail("no job expected"))
    assert lookup.main(["--fetch", "page", "A"]) == 0
    out = capsys.readouterr()
    assert "hello" in out.out and "no runner job" in out.err


def test_miss_without_fetch_exits_3(cache, capsys):
    assert lookup.main(["page", "Nope"]) == 3
    assert "not cached" in capsys.readouterr().out


def test_prices_fresh_for_one_hour_only(cache):
    idx = {}
    now = lookup.now_utc()
    lookup.store(idx, {"api": "/v2/commerce/prices", "id": "19976"}, {"id": 19976}, now - dt.timedelta(hours=2), "api")
    lookup.store(idx, {"api": "/v2/items", "id": "19976"}, {"id": 19976}, now - dt.timedelta(hours=2), "api")
    fresh, stale, _ = lookup.classify([{"api": "/v2/commerce/prices", "id": "19976"}, {"api": "/v2/items", "id": "19976"}], idx, 7, now)
    assert stale == [{"api": "/v2/commerce/prices", "id": "19976"}] and fresh == [{"api": "/v2/items", "id": "19976"}]


def test_cancelled_run_is_asked_once_more(cache, monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(lookup, "git", lambda *a: "data-lookup-cache")
    monkeypatch.setattr(lookup, "dispatch", lambda units, ref, wait: calls.append(ref) or ("cancelled" if len(calls) == 1 else "success"))
    lookup.main(["--fetch", "page", "Nope"])
    assert calls == ["data-lookup-cache", "data-lookup-cache"]


def test_a_wiki_that_refuses_the_runner_is_not_asked_again(monkeypatch):
    asked = []

    def refuse(url, lane, gap):
        asked.append(url)
        raise OSError("HTTP Error 403: Forbidden")
    monkeypatch.setattr(lookup, "http_get", refuse)
    monkeypatch.setattr(lookup, "_wiki_refused", 0)
    assert lookup.fetch_pages([f"Page {i}" for i in range(60)], log=lambda *_: None) == {}
    assert len(asked) == lookup.WIKI_GIVE_UP
