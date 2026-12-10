import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import envoy_armor as ea  # noqa: E402
import lookup  # noqa: E402


def _pack():
    def node(i, name, sources=None):
        return {"id": i, "type": "craft", "name": name, "item_id": None, "sources": sources or [{"kind": "other", "inputs": []}], "guidance": {}}
    nodes = {i: node(i, i) for i in ("currency:19", "currency:1", "currency:29", "item:46683")}
    nodes["item:80516"] = node("item:80516", "Envoy Insignia", [{"kind": "vendor", "inputs": [], "vendors": []}])
    for k, p in enumerate(ea.CONFIG["weights"]["Light"]):
        sheet = f"item:{900 + k}"
        nodes[sheet] = node(sheet, "Recipe: " + p, [{"kind": "vendor", "inputs": [], "vendors": []}])
        nodes[f"item:{k}"] = node(f"item:{k}", p, [{"kind": "craft", "inputs": [], "recipe_sheet": sheet}])
    return {}, nodes


def test_one_chest_gives_the_six_pieces_of_a_weight():
    final, nodes = _pack()
    st, warn = ea.apply(final, nodes)
    assert st == {"pieces": 6, "unlocks": 7, "new_nodes": 4} and not warn
    s = nodes["item:0"]["sources"][0]
    assert s["open_container"] and s["inputs"] == [{"node_id": "item:78938", "count": 1}]
    assert [b["node_id"] for b in s["byproducts"]] == [f"item:{k}" for k in range(1, 6)]
    chest = nodes["item:78938"]["sources"][0]
    assert chest["achievement_id"] == 3012 and [i["node_id"] for i in chest["inputs"]] == ["ach:2646", "item:78797"]
    assert nodes["ach:2646"]["sources"][0]["inputs"][-1] == {"node_id": "item:77372", "count": 5}
    assert final["raid:gorseval"]["max_runs_per_week"] == 1
    assert final["raid:gorseval"]["yields"] == [{"node_id": "item:77372", "count": 1}]


def test_crafting_opens_with_the_second_collection():
    final, nodes = _pack()
    ea.apply(final, nodes)
    for i in ("item:80516", "item:900", "item:905"):
        u = nodes[i]["sources"][0]["unlock"]
        assert u["achievement_id"] == 3012 and u["items_per"] == "once"
        assert u["items"] == nodes["item:78938"]["sources"][0]["inputs"]   # the same collection as the chest, the same needs


def test_a_pack_without_envoy_armor_is_left_alone():
    nodes = {"item:1": {"id": "item:1", "name": "Dawn", "sources": []}}
    final = {}
    assert ea.apply(final, nodes) == ({"pieces": 0, "unlocks": 0, "new_nodes": 0}, []) and not final and len(nodes) == 1


def test_collections_match_the_official_api():
    c = ea.CONFIG
    for k, reward in (("second", c["second"]["chest"]["item_id"]), ("first", 77392)):
        a = lookup.read_entry(f"api:/v2/achievements:{c[k]['achievement_id']}")["reply"]
        assert a["name"] == c[k]["name"] and len(a["bits"]) == c[k]["steps"]
        assert a["rewards"] == [{"type": "Item", "id": reward, "count": 1}]
    assert all(len(p) == 6 for p in c["weights"].values())
    matches = json.loads((ROOT / "config" / "activity_matches.json").read_text(encoding="utf-8"))
    assert c["thread"]["activity"]["id"] in json.dumps(matches)
