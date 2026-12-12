import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import castora  # noqa: E402
import lookup  # noqa: E402
import renown_hearts as rh  # noqa: E402

DONE, OPEN = [rh.CONFIG["requirement"]], []
GB, HIVE = "Guiding Breath", "wiki:assist_the_kodan_inhabitants_of_harvest_den"


def _v(npc, requires, place="Lowland Shore"):
    return {"npc": npc, "locations": [], "requires": requires, "map": place, "map_id": 1550, "waypoint_chat_code": "[&X]"}


def _pack():
    def node(i, name, *sources):
        return {"id": i, "name": name, "sources": list(sources)}
    three = ["Guiding Breath", "Shading Willow", "Vast Caldera"]
    nodes = {n["id"]: n for n in (
        node("item:102569", "Shard of Lowland Shore",
             *({"kind": "vendor", "inputs": [], "weekly_cap": 7, "cap_group": f"Shard of Lowland Shore: {n}", "vendors": [_v(n, OPEN)]} for n in three)),
        node("item:103038", "Curious Lowland Honeycomb",
             {"kind": "vendor", "inputs": [{"node_id": "currency:2", "count": 1050}], "daily_cap": 1, "vendors": [_v(n, DONE) for n in three]}),
        node("item:68063", "Amalgamated Gemstone"), node("currency:2", "Karma"), node("currency:76", "Ursus Oblige", {"kind": "other", "inputs": []}),
        node("item:1", "Funerary Incense", {"kind": "vendor", "inputs": [], "daily_cap": 1, "vendors": [_v("Embalmer Boran", OPEN, "Domain of Vabbi"),
                                                                                                         _v("A plain merchant", OPEN, "Domain of Vabbi")]}))}
    return {HIVE: {"id": HIVE, "name": "Assist the Kodan Inhabitants of Harvest Den", "expansion": "core", "yields": []}}, nodes


def test_discounted_offer_shares_the_weekly_limit():
    final, nodes = _pack()
    rh.apply(final, nodes)
    rows = [s for s in nodes["item:102569"]["sources"] if s["vendors"][0]["npc"] == GB]
    assert len(rows) == 2 and {s["cap_group"] for s in rows} == {"Shard of Lowland Shore: Guiding Breath"}
    cheap = next(s for s in rows if s.get("offer"))
    assert [(g["node_id"], g["count"]) for g in cheap["inputs"]] == [("item:103038", 1), ("item:68063", 1), ("currency:2", 1050)]
    assert cheap["weekly_cap"] == 7 and cheap["vendors"][0]["heart_activity"] == HIVE
    assert "heart_activity" not in next(s for s in rows if not s.get("offer"))["vendors"][0]   # the standard offer needs no heart


def test_once_a_day_rows_are_split_per_vendor():
    final, nodes = _pack()
    rh.apply(final, nodes)
    rows = [s for s in nodes["item:103038"]["sources"] if s["kind"] == "vendor"]
    assert [len(s["vendors"]) for s in rows] == [1, 1, 1] and all(s["daily_cap"] == 1 for s in rows)


def test_hearts_are_five_minutes_once_a_day():
    final, nodes = _pack()
    rh.apply(final, nodes)
    a = final[HIVE]
    assert (a["est_minutes"], a["max_runs_per_day"], a["expansion"], a["map_ids"]) == (5, 1, "jw", [1550])
    assert a["yields"] == [{"node_id": "item:103038", "count": 2}, {"node_id": "currency:76", "count": 5}]
    assert {"kind": "activity", "inputs": [], "activity_id": HIVE} in nodes["currency:76"]["sources"]
    assert all(s["kind"] == "activity" for s in nodes["currency:76"]["sources"])   # "other" goes once a run gives it
    assert castora.CONFIG["hearts"]["est_minutes"] == 5


def test_repeatable_heart_merchant_without_a_wiki_note():
    final, nodes = _pack()
    rh.apply(final, nodes)
    heart, plain = nodes["item:1"]["sources"][0]["vendors"]
    assert heart["heart_activity"] == "heart:domain_of_vabbi:embalmer_boran" and "heart_activity" not in plain
    assert final[heart["heart_activity"]]["est_minutes"] == 5


def test_applying_twice_changes_nothing():
    final, nodes = _pack()
    rh.apply(final, nodes)
    once = json.dumps([final, nodes], sort_keys=True)
    rh.apply(final, nodes)
    assert json.dumps([final, nodes], sort_keys=True) == once


def test_containers_are_the_api_items():
    for o in rh.CONFIG["discounted"]["offers"]:
        assert lookup.read_entry(f"api:/v2/items:{o['container_id']}")["reply"]["name"] == o["container"]


def test_merchants_are_in_the_wiki_category():
    key = "wiki:" + json.dumps({"action": "query", "cmlimit": "500", "cmnamespace": "0", "cmtitle": "Category:Renown Heart NPCs",
                                "list": "categorymembers"}, sort_keys=True, ensure_ascii=False)
    wiki = {m["title"] for m in lookup.read_entry(key)["reply"]["query"]["categorymembers"]}
    assert {n for m in rh.CONFIG["repeatable"]["maps"].values() for n in m["npcs"]} <= wiki
    assert {h["npc"] for h in rh.CONFIG["tiered"]["hearts"]} <= wiki
