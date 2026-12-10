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
