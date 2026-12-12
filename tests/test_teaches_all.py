"""teaches_all on recipe sheets (queue D9, DATA_HANDOVER 42): one use teaches every linked recipe, read from the API."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_pack as bp  # noqa: E402
import lookup  # noqa: E402


def _craft(rid, sheet):
    return {"kind": "craft", "recipe_id": rid, "recipe_sheet": sheet, "inputs": []}


def _nodes():
    return {
        "item:1": {"id": "item:1", "name": "Box of Recipes: Test", "item_id": 1, "sources": []},
        "item:2": {"id": "item:2", "name": "Choice Book", "item_id": 2, "sources": []},
        "item:3": {"id": "item:3", "name": "Recipe: One", "item_id": 3, "sources": []},
        "item:4": {"id": "item:4", "name": "Box of Recipes: Short", "item_id": 4, "sources": []},
        "item:10": {"id": "item:10", "name": "A", "sources": [_craft(100, "item:1"), _craft(200, "item:2")]},
        "item:11": {"id": "item:11", "name": "B", "sources": [_craft(101, "item:1"), _craft(201, "item:2")]},
        "item:12": {"id": "item:12", "name": "C", "sources": [_craft(300, "item:3")]},
        "item:13": {"id": "item:13", "name": "D", "sources": [_craft(400, "item:4"), _craft(401, "item:4")]},
    }


def test_marks_only_unlocks_that_teach_every_linked_recipe(tmp_path):
    (tmp_path / "item-unlocks.json").write_text(json.dumps({
        "1": {"type": "Consumable", "details_type": "Unlock", "recipe_id": 100, "extra_recipe_ids": [101, 102]},
        "2": {"type": "Container", "details_type": "Default", "recipe_id": None, "extra_recipe_ids": []},
        "4": {"type": "Consumable", "details_type": "Unlock", "recipe_id": 400, "extra_recipe_ids": []},
    }), encoding="utf-8")
    nodes = _nodes()
    marked, warn = bp.mark_teaches_all(bp.Http(tmp_path, offline=True), nodes)
    assert marked == 1
    assert nodes["item:1"].get("teaches_all") is True
    assert "teaches_all" not in nodes["item:2"]      # a choice book: one recipe a use
    assert "teaches_all" not in nodes["item:3"]      # one linked recipe: never asked
    assert "teaches_all" not in nodes["item:4"]      # the API does not list 401
    assert len(warn) == 2 and any("Choice Book" in w for w in warn) and any("[401]" in w for w in warn)


def test_snapshot_unlocks_match_the_cached_api_answers():
    snap = json.loads((ROOT / "snapshot" / "item-unlocks.json").read_text(encoding="utf-8"))
    assert snap
    for i, u in snap.items():
        e = lookup.read_entry(f"api:/v2/items:{i}")
        if e is None:
            continue
        r = e["reply"]
        d = r.get("details") or {}
        assert u == {"type": r["type"], "details_type": d.get("type"), "recipe_id": d.get("recipe_id"),
                     "extra_recipe_ids": d.get("extra_recipe_ids", [])}, i


def test_every_linked_sheet_with_several_recipes_teaches_them_at_once():
    au = json.loads((ROOT / "config" / "audit_sources.json").read_text(encoding="utf-8"))
    snap = json.loads((ROOT / "snapshot" / "item-unlocks.json").read_text(encoding="utf-8"))
    per = {}
    for c in au["recipe_sheets"]["sheets"]:
        per.setdefault(c["item_id"], set()).add(int(c["recipe_id"]))
    for item_id, recipes in per.items():
        if len(recipes) < 2:
            continue
        u = snap[str(item_id)]
        if item_id in (89541, 45198):   # Dragonsblood Weapon Recipe Book, Recipe: Ascended Inscription: the player chooses one
            assert u["type"] == "Container", item_id
            continue
        assert u["details_type"] == "Unlock" and recipes <= {u["recipe_id"], *u["extra_recipe_ids"]}, item_id
