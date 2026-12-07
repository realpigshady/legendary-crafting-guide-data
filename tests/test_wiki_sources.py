import json
import sys
import urllib.parse
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import wiki_sources as ws  # noqa: E402

FIX = Path(__file__).resolve().parent / "fixtures"
CUR = {"Coin": 1, "Karma": 2, "Spirit Shard": 23, "Trade Contract": 34}


def reply(name):
    return json.loads((FIX / f"smw_{name}.json").read_text())


def test_vendor_sources_group_costs_and_resolve_currencies():
    rows = [r for r in ws.rows(reply("ask_vendor_multi")) if r["Sells item"] == ["Mystic Runestone"]]
    srcs, cost_items = ws.vendor_sources("Mystic Runestone", rows, CUR)
    # "1 Gold" and "10000 Coin" are the same price: one source, every vendor listed under it
    coin = [s for s in srcs if s["inputs"] == [{"node_id": "currency:1", "count": 10000}]]
    free = [s for s in coin if not any(k in s for k in ("daily_cap", "weekly_cap", "max_units"))]
    assert len(free) == 1 and free[0]["output_count"] == 1                # capped offers are separate sources
    npcs = [v["npc"] for v in free[0]["vendors"]]
    assert "Miyani" in npcs and not free[0]["vendors"][0]["requires"]      # no-requirement vendors first
    assert len({json.dumps({k: v for k, v in s.items() if k != "vendors"}, sort_keys=True) for s in srcs}) == len(srcs)


def test_vendor_cost_items_join_the_walk():
    rows = [r for r in ws.rows(reply("ask_vendor_multi")) if r["Sells item"] == ["Funerary Incense"]]
    srcs, cost_items = ws.vendor_sources("Funerary Incense", rows, CUR)
    ids = [i["node_id"] for s in srcs for i in s["inputs"]]
    assert any(s.get("daily_cap") for s in srcs)                           # purchase caps kept
    assert "currency:34" in ids and "@Obsidian Shard" in ids
    assert set(cost_items) >= {"Obsidian Shard", "Glob of Ectoplasm", "Amalgamated Gemstone"}





def test_shard_vendor_caps_keep_each_npc_independent():
    def shard_row(npc, cost="Curious Mursaat Currency"):
        return {
            "_subject": npc + "#shard",
            "Has vendor": [npc],
            "Has context": ["NPC"],
            "Has item cost": [{"Has item currency": cost, "Has item value": "3"}],
            "Has item quantity": ["1"],
            "Has weekly purchase cap": ["7"],
        }

    vendor_sets = {
        "Shard of Janthir Syntri": ["Arid Esker", "Vigilant Dawn", "Whispers of Wind"],
        "Shard of Lowland Shore": ["Guiding Breath", "Shading Willow", "Vast Caldera"],
    }
    for item, npcs in vendor_sets.items():
        # Each NPC has its own seven-per-week allowance.
        srcs, _ = ws.vendor_sources(item, [shard_row(npc) for npc in npcs], CUR)
        assert len(srcs) == 3
        assert all(s["weekly_cap"] == 7 and len(s["vendors"]) == 1 and s["cap_group"] for s in srcs)
        assert {s["vendors"][0]["npc"] for s in srcs} == set(npcs)
        assert len({s["cap_group"] for s in srcs}) == 3

        # A different-price offer at the same NPC must use that NPC's existing cap group.
        for npc in npcs:
            with_discount, _ = ws.vendor_sources(item, [shard_row(npc, "Karma")], CUR)
            assert len(with_discount) == 1
            expected = next(s["cap_group"] for s in srcs if s["vendors"][0]["npc"] == npc)
            assert with_discount[0]["cap_group"] == expected

def test_activity_rows_tracks_and_places():
    tracks = ws.rows(reply("ask_rt_battle"))
    acts = ws.activity_rows("Gift of Battle", [], tracks)
    assert acts == [{"id": "rt:gift_of_battle_item_reward_track:wvw", "name": "Gift of Battle Item Reward Track (WvW)",
                     "mode": "wvw", "count": 1, "chance": "Guaranteed", "note": "reward track, reward 40"}]
    places = ws.activity_rows("Gift of Tarir", ws.rows(reply("ask_rewards_tarir")), [])
    assert {a["id"] for a in places if a["chance"] == "Guaranteed"} >= {"wiki:auric_basin", "wiki:map_completion"}


def test_achievement_sources():
    rows = [{"_subject": "Nevermore IV: The Raven Spirit", "Gives item": ["Gift of the Raven Spirit"], "Has game id": [2550],
             "Has canonical name": ["Nevermore IV: The Raven Spirit"], "Has achievement page": [], "Is historical": ["f"]}]
    assert ws.achievement_sources("Gift of the Raven Spirit", rows) == [
        {"kind": "reward", "inputs": [], "achievement_id": 2550, "achievement_name": "Nevermore IV: The Raven Spirit",
         "wiki_page": "Nevermore IV: The Raven Spirit"}]


class FakeAsk:
    def __init__(self):
        self.down = False
        self.calls = 0

    def __call__(self, params):
        if self.down:
            raise OSError("down")
        self.calls += 1
        q = params["query"]
        assert q.startswith("[[Sells item::Mystic Runestone||Gift of Glory")
        return reply("ask_vendor_multi")


def test_store_splits_per_item_and_falls_back(tmp_path):
    fake = FakeAsk()
    s = ws.SourceStore(tmp_path, fake)
    got = s.get("vendor", ["Mystic Runestone", "Gift of Glory"])
    assert got["Gift of Glory"] and all(r["Sells item"] == ["Gift of Glory"] for r in got["Gift of Glory"])
    assert fake.calls == 1
    s2 = ws.SourceStore(tmp_path, fake)        # fresh: from the store, no request
    assert s2.get("vendor", ["Gift of Glory"]) == {"Gift of Glory": got["Gift of Glory"]} and fake.calls == 1
    for p in (tmp_path / "wiki-sources").glob("*.json"):   # old answers + wiki down: stored ones are used
        d = json.loads(p.read_text()); d["fetched"] = 0; p.write_text(json.dumps(d))
    fake.down = True
    s3 = ws.SourceStore(tmp_path, fake)
    assert s3.get("vendor", ["Mystic Runestone"])["Mystic Runestone"] and s3.down
    with pytest.raises(ws.WikiSourcesDown):
        s3.get("vendor", ["Never Asked"])


def test_locations_query_asks_map_id_and_category():
    q = ws.QUERIES["locations"](["Raid"])
    assert "?Has map id" in q and "?Category" in q


def test_excluded_trades_drop_owner_ruled_out_offers():
    # owner 2026-11-10 (config/excluded_trades.json): costume trade-ins for Baubles are never sources
    row = lambda cost: {"Has item cost": [{"Has item currency": cost, "Has item value": "1"}], "Has item quantity": [5],
                        "Has vendor": ["Super Adventure Box Trader"], "Has context": ["NPC"], "_subject": "x#1"}
    srcs, _ = ws.vendor_sources("Bauble", [row("Princess Miya's Wig"), row("Continue Coin")], CUR)
    assert [s["inputs"][0]["name"] for s in srcs] == ["Continue Coin"]
    srcs, _ = ws.vendor_sources("Mystic Crystal", [row("Bauble Bubble")], CUR)
    assert srcs == []


def test_salvage_sources_one_parent_and_gear_wide_drops():
    rws = [{"_subject": "Ravenswood Staff", "Has canonical name": ["Ravenswood Staff"], "Salvages into": ["Spirit of the Ravenswood Staff"]}]
    src, parents = ws.salvage_sources("Spirit of the Ravenswood Staff", rws)
    assert parents == ["Ravenswood Staff"]
    assert src == [{"kind": "vendor", "inputs": [{"node_id": "@Ravenswood Staff", "count": 1}], "open_container": True,
                    "salvage": True, "output_count": 1}]
    many = [{"_subject": f"Gear {i}", "Salvages into": ["Ball of Dark Energy"]} for i in range(ws.MAX_SALVAGE_PARENTS + 1)]
    assert ws.salvage_sources("Ball of Dark Energy", many) == ([], [])


def test_range_quantity_is_midpoint():
    # SPEC §3.3 "Range quantities": no distribution on the wiki, so the midpoint
    assert ws._qty(["2-5"]) == 3.5
    assert ws._qty(["40–43"]) == 41.5
    assert ws._qty(["10-20"]) == 15 and isinstance(ws._qty(["10-20"]), int)
    assert ws._qty(["1 to 2"]) == 1.5
    assert ws._qty([7]) == 7 and ws._qty(["1,250"]) == 1250
    assert ws._qty([]) is None and ws._qty(["?"]) is None


def test_range_container_source_gets_expected_output():
    rws = [{"Contained in": ["Box"], "Has contained item chance": ["Guaranteed"],
            "Has contained item quantity": ["2-5"], "Is historical": ["f"], "_subject": "Box#c1"}]
    (src,), names = ws.container_sources("Lump of Mistonium", rws)
    assert names == ["Box"] and src["output_count"] == 3 and src["expected_output"] == 3.5
    rws[0]["Has contained item quantity"] = ["2-4"]
    (src,), _ = ws.container_sources("Lump of Mistonium", rws)
    assert src["output_count"] == 3 and "expected_output" not in src


def test_range_reward_row_count_is_midpoint():
    rows = ws.activity_rows("Festival Token", [{"Rewarded by": ["Dolyak Race"], "Has rewarded item chance": ["Guaranteed"],
                                                "Has rewarded item quantity": ["40-43"], "_subject": "Dolyak Race#r1"}], [])
    assert rows[0]["count"] == 41.5


def test_trader_names_take_the_npc_of_a_merchandise_subpage():
    nodes = [{"id": "item:1", "sources": [
        {"kind": "vendor", "vendors": [
            {"npc": "Gharr Leadclaw/Bulk Exchanges", "locations": ["Outer Ring"], "requires": []},
            {"npc": "Gharr Leadclaw/Weekly, Map Currency & Essence", "locations": ["Outer Ring"], "requires": []},
            {"npc": "Miyani", "locations": ["Trader's Forum"], "requires": []},
            {"npc": "Some/Name", "locations": [], "requires": []}]},
        {"kind": "craft", "inputs": []}]}]
    asked = []

    def cats_of(pages):
        asked.append(pages)
        return {p: [{"Category": ["Category:Vendor merchandise subpages"]}] for p in pages if p.startswith("Gharr")}

    st = ws.trader_names(nodes, cats_of)
    vs = nodes[0]["sources"][0]["vendors"]
    assert [v["npc"] for v in vs] == ["Gharr Leadclaw", "Miyani", "Some/Name"]   # one Gharr per area; "/" alone is not a subpage
    assert st["renamed"] == {"Gharr Leadclaw/Bulk Exchanges": "Gharr Leadclaw",
                             "Gharr Leadclaw/Weekly, Map Currency & Essence": "Gharr Leadclaw"}
    assert asked == [["Gharr Leadclaw/Bulk Exchanges", "Gharr Leadclaw/Weekly, Map Currency & Essence", "Some/Name"]]
