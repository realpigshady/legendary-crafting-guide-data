"""Achievements that count progress (DATA_HANDOVER 34, rules R23 and R32), from config/achievement_progress.json.

Klobjarne Geirr's three memories. On the reward source of each listed achievement:
  unlock_inputs  the item that opens it (a Recollection, 25 Amalgamated Gemstones), as a vendor node of its own
  inputs         its progress, a node "progress:<achievement id>" that the counting runs yield
  tracked        no progress node and no run: it fills up while the listed maps are played
and steps 1 at almost no time: the runs carry the time. raid_bosses adds the pack records that carry the progress
of raid bosses only the overlay has (matched in config/activity_matches.json).
Missing targets are warnings, never failures.
"""
from __future__ import annotations

import json
import urllib.parse
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "achievement_progress.json").read_text(encoding="utf-8"))
WIKI = "https://wiki.guildwars2.com/wiki/"


def _guidance(page: str, text: str) -> dict:
    return {"wiki_url": WIKI + urllib.parse.quote(page.replace(" ", "_")), "text": text, "waypoint_chat_code": None}


def apply(final: dict[str, dict], nodes: dict[str, dict], config: dict = CONFIG) -> tuple[dict, list[str]]:
    warn: list[str] = []
    st = {"achievements": 0, "unlock_nodes": 0, "progress_nodes": 0, "runs": 0, "tracked": 0, "raid_bosses": 0}
    price = config["unlock_price"]
    if price["node_id"] not in nodes:
        return st, [f"achievement progress: {price['node_id']} not in this pack; nothing added"]
    for e in config["achievements"]:
        aid = e["achievement_id"]
        rewards = [s for n in nodes.values() for s in n["sources"] if s["kind"] == "reward" and s.get("achievement_id") == aid]
        if not rewards:
            warn.append(f"achievement progress: {aid} ({e['name']}) is no reward source in this pack")
            continue
        u = e["unlock"]
        uid = f"item:{u['item_id']}"
        if uid not in nodes:
            nodes[uid] = {"id": uid, "type": "vendor", "name": u["name"], "item_id": u["item_id"],
                          "sources": [{"kind": "vendor", "inputs": [dict(price)], "output_count": 1,
                                       "vendors": [json.loads(json.dumps(config["vendor"]))]}],
                          "guidance": _guidance(u["name"], f"Opens (or resets) the achievement {e['name']}: no progress counts before it.")}
            st["unlock_nodes"] += 1
        p = e.get("progress")
        pid = f"progress:{aid}"
        if p:
            if p["total"] < 1 or not p["runs"]:
                raise ValueError(f"achievement progress: {aid} needs a total and runs")
            for b in config["raid_bosses"]["activities"]:
                if b["id"] in p["runs"] and b["id"] not in final:
                    final[b["id"]] = {"id": b["id"], "name": b["name"], "mode": "pve", "expansion": config["raid_bosses"]["expansion"],
                                      "max_runs_per_week": 1, "yields": [], "map_ids": list(config["raid_bosses"]["map_ids"]),
                                      "guidance": {"text": "Raid boss in Mount Balrior", "wiki_url": _guidance(b["wiki_page"], "")["wiki_url"]},
                                      "category": "Raids", "_cats": []}   # no festival to look up
                    st["raid_bosses"] += 1
            runs = []
            for a, count in p["runs"].items():
                if a not in final:
                    warn.append(f"achievement progress: {a} (counts for {e['name']}) is not in this pack")
                    continue
                if not any(y["node_id"] == pid for y in final[a].setdefault("yields", [])):
                    final[a]["yields"].append({"node_id": pid, "count": count})
                runs.append(a)
            if not runs:
                warn.append(f"achievement progress: no run counts for {e['name']}; left as it was")
                continue
            nodes[pid] = {"id": pid, "type": "drop", "name": p["name"], "item_id": None,
                          "sources": [{"kind": "activity", "inputs": [], "activity_id": a} for a in runs],
                          "guidance": _guidance("Legendary Spear: Klobjarne Geirr", p["text"])}
            st["progress_nodes"] += 1
            st["runs"] += len(runs)
        for s in rewards:
            s["unlock_inputs"] = [{"node_id": uid, "count": 1}]
            s["steps"] = 1
            s["step_minutes"] = config["step_minutes"]
            if p and not any(i["node_id"] == pid for i in s["inputs"]):
                s["inputs"].append({"node_id": pid, "count": p["total"]})
            if e.get("tracked"):
                s["tracked"] = json.loads(json.dumps(e["tracked"]))
                st["tracked"] += 1
        st["achievements"] += 1
    return st, warn
