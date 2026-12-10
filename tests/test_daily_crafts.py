import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import daily_crafts as dc  # noqa: E402
import lookup  # noqa: E402


def node(item_id, name, *kinds):
    return {"id": f"item:{item_id}", "name": name, "item_id": item_id, "sources": [{"kind": k, "inputs": []} for k in kinds]}


def test_config_is_the_api_list():
    api = lookup.read_entry("api:/v2/dailycrafting")
    assert api is not None
    assert sorted(e["api_id"] for e in dc.CONFIG["items"]) == sorted(api["reply"])


def test_every_recipe_of_the_item_is_marked_and_nothing_else():
    nodes = {n["id"]: n for n in (node(46742, "Lump of Mithrillium", "craft", "craft"),
                                  node(43772, "Charged Quartz Crystal", "craft", "reward"),
                                  node(19684, "Mithril Ingot", "craft"))}
    st, _ = dc.apply(nodes)
    assert st == {"items": 2, "recipes": 3}
    assert [s.get("max_crafts_per_day") for s in nodes["item:46742"]["sources"]] == [1, 1]
    assert [s.get("max_crafts_per_day") for s in nodes["item:43772"]["sources"]] == [1, None]
    assert "max_crafts_per_day" not in nodes["item:19684"]["sources"][0]
    assert all("daily_cap" not in s for n in nodes.values() for s in n["sources"])


def test_wrong_name_or_no_recipe_is_a_warning():
    nodes = {n["id"]: n for n in (node(46742, "Something else", "craft"), node(46740, "Spool of Silk Weaving Thread", "other"))}
    st, warn = dc.apply(nodes)
    assert st == {"items": 0, "recipes": 0}
    assert len(warn) == 5
    assert "max_crafts_per_day" not in nodes["item:46742"]["sources"][0]
