"""Perfected Envoy's first set: the two Envoy collections as its source (owner 2026-12-10), from config/envoy_armor.json.

Envoy Armor II gives one chest with the six Refined Envoy pieces of one weight. Adds
  ach:2646        Envoy Armor I, the collection before it: its steps, its costs and five weekly Spirit Threads
  item:77372      Spirit Thread, one a week from Gorseval (a record that only carries it: config/activity_matches.json
                  names the overlay's raid record)
  item:78797      Crystalline Heart, 100 Crystalline Ingots
  item:78938      the chest, reward of Envoy Armor II (takes Envoy Armor I and the heart)
and on each Refined Envoy piece a source "open the chest" whose byproducts are the other five pieces. The Envoy Insignia
and the 18 recipe sheets get unlock (Envoy Armor II, once): without the collection no piece can be crafted.
Missing targets are warnings, never failures.
"""
from __future__ import annotations

import json
import urllib.parse
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "envoy_armor.json").read_text(encoding="utf-8"))
WIKI = "https://wiki.guildwars2.com/wiki/"


def _guidance(page: str, text: str) -> dict:
    return {"wiki_url": WIKI + urllib.parse.quote(page.replace(" ", "_")), "text": text, "waypoint_chat_code": None}


def _reward(c: dict, inputs: list[dict]) -> dict:
    return {"kind": "reward", "inputs": inputs, "achievement_id": c["achievement_id"], "achievement_name": c["name"],
            "wiki_page": c["name"], "steps": c["steps"], "step_minutes": c["step_minutes"]}


def apply(final: dict[str, dict], nodes: dict[str, dict], config: dict = CONFIG) -> tuple[dict, list[str]]:
    st = {"pieces": 0, "unlocks": 0, "new_nodes": 0}
    by_name = {n["name"]: n for n in nodes.values()}
    sets = {w: [by_name[p] for p in pieces if p in by_name] for w, pieces in config["weights"].items()}
    if not any(sets.values()):
        return st, []   # no Envoy armor in this pack
    first, second, heart, thread = config["first"], config["second"], config["heart"], config["thread"]
    needs = [g["node_id"] for g in first["costs"] + heart["inputs"]] + [config["insignia"]]
    missing = [i for i in needs if i not in nodes]
    if missing:
        return st, [f"envoy armor: {', '.join(missing)} not in this pack; the first set is left out"]

    def add(nid: str, kind: str, name: str, item_id: int | None, sources: list[dict], text: str, page: str | None = None) -> None:
        nodes[nid] = {"id": nid, "type": kind, "name": name, "item_id": item_id, "sources": sources,
                      "guidance": _guidance(page or name, text)}
        st["new_nodes"] += 1

    a = thread["activity"]
    tid, hid, cid, aid = (f"item:{thread['item_id']}", f"item:{heart['item_id']}", f"item:{second['chest']['item_id']}",
                          f"ach:{first['achievement_id']}")
    act = final.setdefault(a["id"], {"id": a["id"], "name": a["name"], "mode": "pve", "expansion": a["expansion"],
                                     "max_runs_per_week": 1, "yields": [], "map_ids": list(a["map_ids"]),
                                     "guidance": {"text": "Raid boss in Spirit Vale", "wiki_url": _guidance(a["wiki_page"], "")["wiki_url"]},
                                     "category": "Raids", "_cats": []})
    act["yields"].append({"node_id": tid, "count": 1})
    add(tid, "drop", thread["name"], thread["item_id"], [{"kind": "activity", "inputs": [], "activity_id": a["id"]}],
        f"Gorseval gives one a week while {first['name']} is open. Carry it to a Chak Gerent in Tangled Depths: its death "
        "infuses one thread, and several Gerents can be tagged in one event. Five make the Spirit Weave.")
    npc = {}
    for n in nodes.values():
        for s in n["sources"]:
            for v in s.get("vendors") or []:
                if v["npc"] in heart["npcs"] and not v.get("requires"):
                    npc.setdefault(v["npc"], json.loads(json.dumps(v)))
    add(hid, "vendor", heart["name"], heart["item_id"],
        [{"kind": "vendor", "inputs": [dict(g) for g in heart["inputs"]], "output_count": 1,
          "vendors": [npc.get(x, {"npc": x, "locations": [], "requires": []}) for x in heart["npcs"]]}],
        "Give 100 Crystalline Ingots to Giita, Hamil or Muireall in Lion's Arch (only there). One heart serves the whole collection.")
    add(aid, "achievement", first["name"], None,
        [_reward(first, [dict(g) for g in first["costs"]] + [{"node_id": tid, "count": thread["count"]}])],
        "The 18 items of the first Envoy collection, most of them from the Forsaken Thicket raids. It opens "
        f"{second['name']}. The five Spirit Threads take five weeks: one Gorseval kill a week.")
    nodes[aid]["achievement_id"] = first["achievement_id"]
    add(cid, "collection", second["chest"]["name"], second["chest"]["item_id"],
        [_reward(second, [{"node_id": aid, "count": 1}, {"node_id": hid, "count": 1}])],
        f"Reward of {second['name']}: choose one weight and get all six Refined Envoy pieces of it.")

    for pieces in sets.values():
        for n in pieces:
            src = {"kind": "vendor", "inputs": [{"node_id": cid, "count": 1}], "open_container": True, "output_count": 1,
                   "byproducts": [{"node_id": o["id"], "name": o["name"], "count": 1} for o in pieces if o is not n]}
            n["sources"] = [src, *n["sources"]]
            st["pieces"] += 1
    unlock = {"achievement_id": second["achievement_id"], "achievement_name": second["name"], "wiki_page": second["name"],
              "items": [{"node_id": aid, "count": 1}, {"node_id": hid, "count": 1}], "items_per": "once"}
    sheets = {s["recipe_sheet"] for pieces in sets.values() for n in pieces for s in n["sources"] if s.get("recipe_sheet")}
    for nid in [config["insignia"], *sorted(sheets)]:
        for s in nodes[nid]["sources"]:
            if s["kind"] == "vendor":
                s["unlock"] = json.loads(json.dumps(unlock))
                st["unlocks"] += 1
    return st, []
