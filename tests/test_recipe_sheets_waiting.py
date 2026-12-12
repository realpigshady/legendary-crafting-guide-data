"""config/recipe_sheets_waiting.json (queue D9): researched sheets the addon can't plan yet, ready for Planner."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import audit_sources as au  # noqa: E402
import lookup  # noqa: E402

WAITING = json.loads((ROOT / "config" / "recipe_sheets_waiting.json").read_text(encoding="utf-8"))
GROUPS = ("part_left_to_player", "trading_post_only", "several_recipes", "cheapest_leaves_part")


def test_no_waiting_sheet_is_linked():
    linked = {s["item_id"] for s in au.CONFIG["recipe_sheets"]["sheets"]}
    items = [e["item_id"] for g in GROUPS for e in WAITING[g]["sheets"]]
    assert len(items) == len(set(items)) and not linked & set(items)


def test_taught_recipes_and_collections_match_the_official_api():
    for g in GROUPS:
        for e in WAITING[g]["sheets"]:
            d = lookup.read_entry(f"api:/v2/items:{e['item_id']}")["reply"]["details"]
            assert {r["recipe_id"] for r in e["teaches"]} <= {d["recipe_id"], *d.get("extra_recipe_ids", [])}, e["item"]
            assert (len(e["teaches"]) > 1) == (g == "several_recipes"), e["item"]
            assert e.get("offers") or e.get("given_by") or e.get("chance_drop_from"), e["item"]
            if "given_by" in e:
                b = e["given_by"]
                a = lookup.read_entry(f"api:/v2/achievements:{b['achievement_id']}")["reply"]
                assert a["name"] == b["achievement"] and {"type": "Item", "id": b["in_item_id"], "count": 1} in a["rewards"], e["item"]
