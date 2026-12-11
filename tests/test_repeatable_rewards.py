"""DATA_HANDOVER 40: reward sources of achievements the API flags Repeatable get repeatable: true."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_pack as bp  # noqa: E402


def _nodes():
    def reward(aid, name, **kw):
        return {"kind": "reward", "inputs": [], "achievement_id": aid, "achievement_name": name, **kw}
    return {
        "item:105196": {"id": "item:105196", "name": "Fractalline Spark",
                        "sources": [reward(8814, "Incursive Investigation: Infinite Recursion")]},
        "item:45175": {"id": "item:45175", "name": "Fine Essence of Luck",
                       "sources": [reward(4079, "New Year's Benevolence", output_count=8)]},
        "item:1": {"id": "item:1", "name": "Once", "sources": [reward(10, "Once only"), {"kind": "vendor", "inputs": []}]},
    }


def _api(url):
    ids = [int(x) for x in url.split("ids=")[1].split(",")]
    flags = {8814: ["Repeatable", "Permanent"], 4079: ["Pvp", "Repeatable", "Permanent"], 10: ["Permanent"]}
    return [{"id": i, "flags": flags[i]} for i in ids]


def test_api_repeatable_marked_and_kept_once_respected(tmp_path, monkeypatch):
    http = bp.Http(tmp_path)
    http._fetch = _api
    monkeypatch.setitem(bp.wp._EXTRA_CFG, "repeatable_kept_once", {"_note": "x", "4079": "festival"})
    nodes = _nodes()
    stats, warn = bp.mark_repeatable_rewards(http, nodes)
    assert nodes["item:105196"]["sources"][0]["repeatable"] is True
    assert "repeatable" not in nodes["item:45175"]["sources"][0]
    assert "repeatable" not in nodes["item:1"]["sources"][0]
    assert stats == {"api_repeatable": 2, "marked": [8814], "kept_once": [4079]}
    assert warn == []
    assert json.loads((tmp_path / "achievement-flags.json").read_text()) == {"10": False, "4079": True, "8814": True}


def test_flags_file_answers_when_api_down(tmp_path, monkeypatch):
    (tmp_path / "achievement-flags.json").write_text(json.dumps({"8814": True, "10": False, "4079": True}))
    http = bp.Http(tmp_path, offline=True)
    monkeypatch.setitem(bp.wp._EXTRA_CFG, "repeatable_kept_once", {})
    nodes = _nodes()
    stats, _ = bp.mark_repeatable_rewards(http, nodes)
    assert stats["marked"] == [4079, 8814]


def test_kept_once_no_longer_flagged_warns(tmp_path, monkeypatch):
    http = bp.Http(tmp_path)
    http._fetch = lambda url: [{"id": i, "flags": []} for i in map(int, url.split("ids=")[1].split(","))]
    monkeypatch.setitem(bp.wp._EXTRA_CFG, "repeatable_kept_once", {"4079": "festival"})
    _, warn = bp.mark_repeatable_rewards(http, _nodes())
    assert len(warn) == 1 and "4079" in warn[0]
