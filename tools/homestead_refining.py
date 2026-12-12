"""Homestead refining stations share one weekly limit each (night D8, DATA_HANDOVER 33), from
config/homestead_refining.json.

A station's material trades (vendor sources paid in items) get ``cap_group`` (the station) and, as on every
grouped source, the group's limit in ``weekly_cap``: 200 trades a week. The limit the wiki gives each input
material moves to ``own_weekly_cap``. Trades that need a Trade Efficiency upgrade are dropped. Coin trades
(the Black Market) and every other source stay as they are.

The station upgrades (DATA_HANDOVER 43, night D10) go into the pack field ``homestead_upgrades``, which the addon
does not read yet: per station the Trade Capacity and Trade Efficiency upgrades (id, kind, rarity, effect, cost)
and the dropped trades that one or two efficiency upgrades open. Nothing there is plannable.
"""
from __future__ import annotations

import json
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "homestead_refining.json").read_text(encoding="utf-8"))


LEVEL = {"one": 1, "two": 2}


def _level(requires: list[str], upgrade: str) -> int | None:
    for r in requires:
        if upgrade in r:
            return LEVEL.get(r.split(" ", 1)[0].lower())
    return None


def apply(nodes: dict[str, dict], config: dict = CONFIG, out: dict | None = None) -> tuple[dict, list[str]]:
    """``out`` (optional): station npc -> the trades left out because they need efficiency upgrades."""
    warn: list[str] = []
    st = {"stations": 0, "shared": 0, "upgrade_trades_dropped": 0}
    for c in config["stations"]:
        n = nodes.get(f"item:{c['item_id']}")
        if n is None:
            warn.append(f"homestead refining: {c['item']} not in this pack")
            continue
        keep, shared = [], 0
        for s in n["sources"]:
            trade = (s["kind"] == "vendor" and s["inputs"] and all(i["node_id"].startswith("item:") for i in s["inputs"])
                     and all(v["npc"] == c["npc"] for v in s.get("vendors", [])) and s.get("vendors"))
            if not trade:
                keep.append(s)
                continue
            free = [v for v in s["vendors"] if not any(config["upgrade"] in r for r in v["requires"])]
            if not free:
                st["upgrade_trades_dropped"] += 1
                if out is not None:
                    lv = [_level(v["requires"], config["upgrade"]) for v in s["vendors"]]
                    lv = [x for x in lv if x]
                    out.setdefault(c["npc"], []).append({
                        "efficiency_upgrades": min(lv) if lv else None,
                        "inputs": [{"node_id": i["node_id"], "count": i["count"]} for i in s["inputs"]],
                        "output_count": s.get("output_count", 1),
                        **({"own_weekly_cap": s["weekly_cap"]} if s.get("weekly_cap") else {})})
                continue
            s["vendors"] = free
            if s.get("weekly_cap"):
                s["own_weekly_cap"] = s["weekly_cap"]
            s["weekly_cap"], s["cap_group"] = config["weekly_trades"], c["npc"]
            keep.append(s)
            shared += 1
        if not shared:
            warn.append(f"homestead refining: no material trade at {c['npc']} for {c['item']}")
            continue
        n["sources"] = keep
        st["stations"] += 1
        st["shared"] += shared
    return st, warn


def section(dropped: dict, config: dict = CONFIG) -> list[dict]:
    """The pack field ``homestead_upgrades`` (not read by the addon yet; R34 will read the player's ticks)."""
    out = []
    for c in config["stations"]:
        trades = sorted(dropped.get(c["npc"], []), key=lambda x: (x["efficiency_upgrades"] or 0, x["inputs"][0]["node_id"]))
        out.append({"station": c["npc"], "item_id": c["item_id"], "item": c["item"],
                    "weekly_trades": config["weekly_trades"], "weekly_trades_max": config["weekly_trades_max"],
                    "wiki_revid": c["wiki_revid"], "upgrades": c["upgrades"], "efficiency_trades": trades})
    return out
