import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import homestead_refining as hr  # noqa: E402

FORGE = "Homestead Refinement—Metal Forge"


def row(node, count, cap, *requires):
    return {"kind": "vendor", "inputs": [{"node_id": node, "count": count}], "output_count": 1, "weekly_cap": cap,
            "vendors": [{"npc": FORGE, "locations": [], "requires": list(r)} for r in requires]}


def test_shared_limit_own_limit_and_upgrade_trades():
    coin = row("currency:1", 61600, 1, ())
    reward = {"kind": "reward", "inputs": [], "achievement_id": 8179}
    one = ("one Homestead Upgrade: Ore Trade Efficiency",)
    nodes = {"item:102205": {"id": "item:102205", "name": "Refined Homestead Metal", "sources": [
        row("item:19697", 8, 250, ()), row("item:19697", 4, 250, one), row("item:19699", 4, 250, (), one),
        dict(coin), dict(reward)]}}
    st, warn = hr.apply(nodes)
    s = nodes["item:102205"]["sources"]
    assert st == {"stations": 1, "shared": 2, "upgrade_trades_dropped": 1} and len(warn) == 2
    assert [(x["weekly_cap"], x["own_weekly_cap"], x["cap_group"]) for x in s[:2]] == [(200, 250, FORGE)] * 2
    assert [v["requires"] for v in s[1]["vendors"]] == [[]]
    assert s[2:] == [coin, reward]


def test_upgrade_trades_listed_and_section():
    one = ("one Homestead Upgrade: Ore Trade Efficiency",)
    two = ("two Homestead Upgrade: Ore Trade Efficiency",)
    nodes = {"item:102205": {"id": "item:102205", "name": "Refined Homestead Metal", "sources": [
        row("item:19697", 8, 250, ()), row("item:19697", 4, 250, one), row("item:19697", 2, 250, two)]}}
    out = {}
    st, _ = hr.apply(nodes, out=out)
    assert st["upgrade_trades_dropped"] == 2 and len(nodes["item:102205"]["sources"]) == 1
    assert [(t["efficiency_upgrades"], t["inputs"][0]["count"], t["own_weekly_cap"]) for t in out[FORGE]] == [(1, 4, 250), (2, 2, 250)]
    sec = hr.section(out)
    forge = next(s for s in sec if s["station"] == FORGE)
    assert len(forge["efficiency_trades"]) == 2 and forge["weekly_trades_max"] == 800


def test_upgrade_facts():
    """DATA_HANDOVER 43: per station 2 efficiency and 5 capacity upgrades; capacity adds up from 200 to 800 a week."""
    for s in hr.CONFIG["stations"]:
        kinds = [u["kind"] for u in s["upgrades"]]
        assert kinds.count("efficiency") == 2 and kinds.count("capacity") == 5, s["npc"]
        assert hr.CONFIG["weekly_trades"] + sum(u.get("adds_weekly_trades", 0) for u in s["upgrades"]) == hr.CONFIG["weekly_trades_max"]
        for u in s["upgrades"]:
            assert u["cost"] and all(c["node_id"] and c["count"] > 0 for c in u["cost"]), u["id"]
            assert (u["kind"] == "capacity") == ("adds_weekly_trades" in u)
            assert u.get("adds_weekly_trades", 150 if u["rarity"] == "Exotic" else 100) == (150 if u["rarity"] == "Exotic" else 100)


def test_upgrade_ids_and_rarity_match_the_official_api():
    import lookup
    for s in hr.CONFIG["stations"]:
        for u in s["upgrades"]:
            e = lookup.read_entry(f"api:/v2/items:{u['id']}")
            assert e is not None, u["id"]
            assert e["reply"]["name"] == u["name"] and e["reply"]["rarity"] == u["rarity"], u["id"]
