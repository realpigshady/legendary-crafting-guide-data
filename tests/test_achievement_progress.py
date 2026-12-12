import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import achievement_progress as ap  # noqa: E402
import activity_matches as am  # noqa: E402
import lookup  # noqa: E402


def _pack():
    def memory(i, aid):
        return {"id": f"item:{i}", "name": str(i), "item_id": i, "sources": [{"kind": "reward", "inputs": [], "achievement_id": aid}]}
    nodes = {n["id"]: n for n in (memory(103766, 8449), memory(103833, 8442), memory(103793, 8505),
                                  {"id": "item:68063", "name": "Amalgamated Gemstone", "item_id": 68063, "sources": []})}
    final = {a: {"id": a, "yields": []} for e in ap.CONFIG["achievements"] for a in e.get("progress", {}).get("runs", {})
             if not a.startswith("raid:")}
    return final, nodes


def test_totals_are_the_api_counts():
    for e in ap.CONFIG["achievements"]:
        api = lookup.read_entry(f"api:/v2/achievements:{e['achievement_id']}")["reply"]
        assert api["name"] == e["name"] and "RequiresUnlock" in api["flags"]
        assert (e.get("progress") or e["tracked"])["total"] == api["tiers"][-1]["count"]


def test_unlock_progress_and_tracked():
    final, nodes = _pack()
    st, warn = ap.apply(final, nodes)
    assert not warn and st["achievements"] == 3 and st["unlock_nodes"] == 3 and st["progress_nodes"] == 2
    hunts, victories, adversaries = (nodes[f"item:{i}"]["sources"][0] for i in (103766, 103833, 103793))
    assert hunts["unlock_inputs"] == [{"node_id": "item:103775", "count": 1}]
    assert hunts["inputs"] == [] and hunts["tracked"]["total"] == 250      # no run, no time of its own
    assert victories["inputs"] == [{"node_id": "progress:8442", "count": 100}] and "tracked" not in victories
    assert adversaries["inputs"] == [{"node_id": "progress:8505", "count": 6}]
    assert nodes["item:104037"]["sources"][0]["inputs"] == [{"node_id": "item:68063", "count": 25}]
    assert all(0 < s["step_minutes"] < 0.1 and s["steps"] == 1 for s in (hunts, victories, adversaries))   # 0 = unknown to the addon


def test_runs_yield_the_progress_once():
    final, nodes = _pack()
    ap.apply(final, nodes)
    ap.apply(final, nodes)
    y = {a["id"]: a["yields"] for a in final.values()}
    assert y["evt:public-con:mount_balrior"] == y["evt:public-con:mount_balrior:cm"] == [{"node_id": "progress:8442", "count": 15}]
    assert y["raid:ura"] == [{"node_id": "progress:8442", "count": 35}] and y["loc:mount_balrior"][0]["count"] == 105
    assert y["evt:core-wb:the_shatterer"] == [{"node_id": "progress:8505", "count": 1}]
    assert len(nodes["item:103833"]["sources"][0]["inputs"]) == 1


def test_raid_bosses_are_matched_to_the_overlay():
    matched = {m["wiki"] for m in am.CONFIG["matches"]}
    assert {b["id"] for b in ap.CONFIG["raid_bosses"]["activities"]} <= matched


def test_missing_targets_are_warnings():
    final, nodes = _pack()
    del nodes["item:103833"], final["evt:core-wb:the_shatterer"]
    st, warn = ap.apply(final, nodes)
    assert st["achievements"] == 2 and len(warn) == 2
