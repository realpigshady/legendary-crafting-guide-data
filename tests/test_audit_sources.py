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
        "item:87217": node("item:87217", "Handwoven Olmakhan Bandolier", [{"kind": "reward", "inputs": [], "achievement_id": 4144}]),
        "item:87038": node("item:87038", "Simple Olmakhan Bandolier", [{"kind": "craft", "inputs": []}]),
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
    assert st["salvage_sources"] == 2 and st["extra_nodes"] == sum("item_id" in e for e in au.CONFIG["extra_nodes"]["nodes"])
    # Matrix Cube Key: the Fire Elemental yields it, the node names that activity (DATA_HANDOVER 21)
    assert final["evt:core-wb:fire_elemental"]["yields"] == [{"node_id": "item:19389", "count": 1}]
    assert nodes["item:19389"]["sources"] == [{"kind": "activity", "inputs": [], "activity_id": "evt:core-wb:fire_elemental", "extra_minutes": 30}]
    # recipe sheets: a vendor node at three NPCs for 10 gold, linked to the craft it teaches, not an input (DATA_HANDOVER 26)
    sh = nodes["item:75645"]["sources"][0]
    assert sh["inputs"] == [{"node_id": "currency:1", "count": 100000}]
    assert [v["npc"] for v in sh["vendors"]] == ["Miyani", "Mystic Forge Attendant", "Mystic Forge Keeper"]
    assert all(v["requires"] == [] for v in sh["vendors"])
    g = nodes["item:71655"]["sources"]
    assert g[0]["recipe_sheet"] == "item:75645" and g[0]["inputs"] == [] and "recipe_sheet" not in g[1]
    # 1 in the test pack + the 11 Astralaria collection crafts the config adds itself (DATA_HANDOVER 47)
    assert st["activity_yields"] == 1 and st["recipe_sheets"] == 12
    assert nodes["item:76241"]["sources"][0]["recipe_sheet"] == "item:72043" and nodes["item:75640"]["sources"][0]["output_count"] == 25
    # DATA_HANDOVER 24: achievement nodes with their minutes; Brandstone Research one task a day; Efi takes the bandolier
    m = nodes["ach:4359"]
    assert m["type"] == "achievement" and m["achievement_id"] == 4359 and m["item_id"] is None
    assert m["sources"][0]["kind"] == "reward" and (m["sources"][0]["steps"], m["sources"][0]["step_minutes"]) == (15, 50)
    b = nodes["ach:4000"]["sources"][0]
    assert (b["steps"], b["step_minutes"], b["steps_per_day"]) == (7, 15, 1)
    assert "steps_per_day" not in m["sources"][0]
    assert st["achievement_nodes"] == 8
    h = nodes["item:87217"]["sources"][0]
    assert h["inputs"] == [{"node_id": "item:87038", "count": 1}] and (h["steps"], h["step_minutes"]) == (1, 50)
    assert st["reward_inputs"] == 1
    assert any("4106" in w for w in warn) and any("4112" in w for w in warn)   # not in this small pack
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
    assert nodes["item:87217"]["sources"][0]["inputs"] == [{"node_id": "item:87038", "count": 1}]


def test_janthir_map_masteries_take_the_castora_time():
    """DATA_HANDOVER 35 (owner 2026-12-10): 6 x 50 minutes on every reward of the two Janthir map masteries."""
    final, nodes = _pack()
    for i, ach in ((103578, 8275), (103038, 8275), (102814, 8273), (102494, 8273)):
        nodes[f"item:{i}"] = {"id": f"item:{i}", "type": "drop", "name": str(i), "item_id": i,
                              "sources": [{"kind": "reward", "inputs": [], "achievement_id": ach}],
                              "guidance": {"wiki_url": "", "text": "", "waypoint_chat_code": None}}
    au.apply(final, nodes)
    for i in (103578, 103038, 102814, 102494):
        s = nodes[f"item:{i}"]["sources"][0]
        assert (s["steps"], s["step_minutes"]) == (6, 50)


def test_every_recipe_sheet_has_a_priced_node_and_teaches_one_recipe():
    """DATA_HANDOVER 36 / queue D9: each recipe has one sheet. A sheet linked to several recipes either teaches them all
    with one use (teaches_all from the API, tests/test_teaches_all.py; night 2026-12-12) or is a "choice" book that
    teaches one recipe the player picks: one book per recipe."""
    items = {e["item_id"]: e for e in au.CONFIG["extra_nodes"]["nodes"] if "item_id" in e}
    sheets = au.CONFIG["recipe_sheets"]["sheets"]
    recipes = [(s["recipe_id"], s["item_id"]) for s in sheets]
    assert len(recipes) == len(set(recipes))   # a recipe several sheets teach is linked to each (any_of; Planner D9 (c))
    for s in sheets:
        e = items.get(s["item_id"])
        if e is None:
            continue   # walked by the builder (DATA_HANDOVER 24)
        assert e["name"] == s["item"] and e["sources"], s["item"]
        for src in e["sources"]:
            assert src["kind"] != "vendor" or src["inputs"] or src.get("free"), s["item"]   # free: Recipe: Legendary Inscription (0 karma)


def test_recipe_sheets_match_the_official_api():
    """Every sheet's taught recipe is in the cached API item (lookup/), never guessed."""
    import lookup
    seen = 0
    for s in au.CONFIG["recipe_sheets"]["sheets"]:
        if s.get("choice") or s["item"] == "Recipe: Exalted Focus Core":
            continue   # a choice of recipes; a link that rests on the wiki (config note)
        entry = lookup.read_entry(f"api:/v2/items:{s['item_id']}")
        if entry is None:
            continue
        d = entry["reply"]["details"]
        assert s["recipe_id"] in [d["recipe_id"], *d.get("extra_recipe_ids", [])], s["item"]
        seen += 1
    assert seen >= 32
