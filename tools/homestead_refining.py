"""Homestead refining stations share one weekly limit each (night D8, DATA_HANDOVER 33), from
config/homestead_refining.json.

A station's material trades (vendor sources paid in items) get ``cap_group`` (the station) and, as on every
grouped source, the group's limit in ``weekly_cap``: 200 trades a week. The limit the wiki gives each input
material moves to ``own_weekly_cap``. Trades that need a Trade Efficiency upgrade are dropped. Coin trades
(the Black Market) and every other source stay as they are.
"""
from __future__ import annotations

import json
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "homestead_refining.json").read_text(encoding="utf-8"))


def apply(nodes: dict[str, dict], config: dict = CONFIG) -> tuple[dict, list[str]]:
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
