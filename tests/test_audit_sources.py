import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import audit_sources as au  # noqa: E402


def _pack():
    def node(i, name, sources):
        return {"id": i, "type": "drop", "name": name, "item_id": int(i.split(":")[1]), "sources": sources,
                "guidance": {"wiki_url": "", "text": "", "waypoint_chat_code": None}}
    nodes = {
        "item:71994": node("item:71994", "Ball of Dark Energy", [{"kind": "other", "inputs": []}]),
        "item:68352": node("item:68352", "Chest of Legendary Crafting Materials",
                           [{"kind": "reward", "inputs": [], "achievement_id": 5872}]),
        "item:73624": node("item:73624", "Finite Result", [{"kind": "craft", "inputs": []}]),
        "item:75066": node("item:75066", "Spirit of the Finite Result",
                           [{"kind": "vendor", "inputs": [{"node_id": "item:73624", "count": 1}], "open_container": True,
                             "salvage": True, "output_count": 1}]),
        "item:106467": node("item:106467", "Gift of Shipwreck Strand Exploration",
                            [{"kind": "vendor", "inputs": [{"node_id": "currency:1", "count": 500000}]},
                             {"kind": "activity", "inputs": [], "activity_id": "wiki:shipwreck_strand"}]),
        "item:71655": node("item:71655", "Gift of Blood",
                           [{"kind": "craft", "inputs": [], "recipe_id": "11736"}, {"kind": "vendor", "inputs": []}]),
    }
    final = {"wiki:shipwreck_strand": {"id": "wiki:shipwreck_strand"},
             "evt:core-wb:fire_elemental": {"id": "evt:core-wb:fire_elemental", "yields": []}}
    return final, nodes


def test_audit_sources():
    final, nodes = _pack()
    st, warn = au.apply(final, nodes)
    # reward steps (DATA_HANDOVER 2)
    r = nodes["item:68352"]["sources"][0]
    assert (r["steps"], r["step_minutes"]) == (1, 20)
    # Ball of Dark Energy: two chest salvages replace "other"; chests become nodes (DATA_HANDOVER 1)
    ball = nodes["item:71994"]["sources"]
    assert [s["inputs"][0]["node_id"] for s in ball] == ["item:49208", "item:71413"]
    assert all(s["salvage"] and s["open_container"] and s["output_count"] == 1 for s in ball)
    assert nodes["item:49208"]["name"] == "Ascended Armor Chest"
    # Finite Result salvage gives 5 Balls as a byproduct
    assert nodes["item:75066"]["sources"][0]["byproducts"] == [{"node_id": "item:71994", "name": "Ball of Dark Energy", "count": 5}]
    # Fractal Journal from 28 pages (DATA_HANDOVER 7)
    j = nodes["item:75439"]["sources"][0]
    assert j["kind"] == "craft" and j["inputs"] == [{"node_id": "item:73834", "count": 28}] and j["disciplines"] == []
    assert "item:73834" in nodes
    # the map vendor sells only after map completion (DATA_HANDOVER 10); the activity source is untouched
    v, a = nodes["item:106467"]["sources"]
    assert v["after_activity"] == "wiki:shipwreck_strand" and "after_activity" not in a
    assert st["salvage_sources"] == 2 and st["extra_nodes"] == 85   # 13 + 62 boxes the overlay opens (Data 2026-12-04) + 10
    # Matrix Cube Key: the Fire Elemental yields it, the node names that activity (DATA_HANDOVER 21)
    assert final["evt:core-wb:fire_elemental"]["yields"] == [{"node_id": "item:19389", "count": 1}]
    assert nodes["item:19389"]["sources"] == [{"kind": "activity", "inputs": [], "activity_id": "evt:core-wb:fire_elemental"}]
    # recipe sheets: a vendor node at three NPCs for 10 gold, linked to the craft it teaches, not an input (DATA_HANDOVER 26)
    sh = nodes["item:75645"]["sources"][0]
    assert sh["inputs"] == [{"node_id": "currency:1", "count": 100000}]
    assert [v["npc"] for v in sh["vendors"]] == ["Miyani", "Mystic Forge Attendant", "Mystic Forge Keeper"]
    assert all(v["requires"] == [] for v in sh["vendors"])
    g = nodes["item:71655"]["sources"]
    assert g[0]["recipe_sheet"] == "item:75645" and g[0]["inputs"] == [] and "recipe_sheet" not in g[1]
    assert st["activity_yields"] == 1 and st["recipe_sheets"] == 1
    # +4 Agony Infusion: the Artificer recipe (2 x +3 + 1 reagent); +5 also from INFUZ-5959 (DATA_HANDOVER 8)
    c = nodes["item:49427"]["sources"][0]
    assert c["recipe_id"] == "7853" and c["inputs"] == [{"node_id": "item:49426", "count": 2}, {"node_id": "item:46747", "count": 1}]
    v = [s for s in nodes["item:49428"]["sources"] if s["kind"] == "vendor"]
    assert len(v) == 2 and v[0]["vendors"][0]["npc"] == "INFUZ-5959" and v[0]["inputs"][0] == {"node_id": "item:49424", "count": 16}
    assert nodes["item:75919"]["sources"] == [{"kind": "trading_post", "inputs": []}]
    # idempotent
    au.apply(final, nodes)
    assert len(nodes["item:71994"]["sources"]) == 2 and len(nodes["item:75066"]["sources"][0]["byproducts"]) == 1
    assert final["evt:core-wb:fire_elemental"]["yields"] == [{"node_id": "item:19389", "count": 1}]
