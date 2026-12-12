"""Once-a-day crafts (night D6, 2026-12-10), from config/daily_crafts.json (official API /v2/dailycrafting).

Every craft source of a listed item gets ``max_crafts_per_day: 1``. The limit is the item's: all its craft
sources share it, whichever recipe is used. Other sources of the item (rewards, vendors) are not limited.
A listed item that is missing, has another name, or has no craft source is a warning, never a failure.
"""
from __future__ import annotations

import json
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "daily_crafts.json").read_text(encoding="utf-8"))


def apply(nodes: dict[str, dict], config: dict = CONFIG) -> tuple[dict, list[str]]:
    warn: list[str] = []
    st = {"items": 0, "recipes": 0}
    for e in config["items"]:
        n = nodes.get(f"item:{e['item_id']}")
        if n is None:
            warn.append(f"daily crafts: {e['name']} not in this pack")
            continue
        if n["name"] != e["name"]:
            warn.append(f"daily crafts: item {e['item_id']} is {n['name']}, not {e['name']}; no limit set")
            continue
        crafts = [s for s in n["sources"] if s["kind"] == "craft"]
        if not crafts:
            warn.append(f"daily crafts: {e['name']} has no craft source")
            continue
        for s in crafts:
            s["max_crafts_per_day"] = 1
        st["items"] += 1
        st["recipes"] += len(crafts)
    return st, warn
