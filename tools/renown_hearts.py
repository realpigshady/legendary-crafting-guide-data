"""Daily renown hearts as 5-minute runs, and the vendor offers they open (DATA_HANDOVER 31 and 32, rules R15 and R31),
from config/renown_hearts.json.

  split_per_vendor  a once-a-day offer at several vendors becomes one row (and one daily limit) a vendor
  discounted        the Janthir shards' second, cheaper offer, open once the vendor's heart is done; it shares the
                    standard offer's weekly limit (cap_group)
  tiered            Janthir Wilds and Visions of Eternity hearts: the run (time, once a day, map, guaranteed loot), and
                    heart_activity on the vendor entries whose requirement asks for the finished heart
  repeatable        hearts of the Season 3, Path of Fire, Season 4 and End of Dragons maps: one run per merchant the
                    pack uses, and heart_activity on every entry of that merchant

Runs after the vendor waypoints: a heart takes its merchant's waypoint. Missing targets are warnings, never failures.
"""
from __future__ import annotations

import json
import re
import urllib.parse
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "renown_hearts.json").read_text(encoding="utf-8"))
WIKI = "https://wiki.guildwars2.com/wiki/"


def _url(page: str) -> str:
    return WIKI + urllib.parse.quote(page.replace(" ", "_"))


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def _entries(nodes: dict[str, dict]):
    for n in nodes.values():
        for s in n["sources"]:
            for v in s.get("vendors") or []:
                yield v


def _link(nodes: dict[str, dict], node_id: str, act_id: str) -> None:
    srcs = nodes[node_id]["sources"]
    if not any(s.get("activity_id") == act_id for s in srcs):
        srcs[:] = [s for s in srcs if s["kind"] != "other"] + [{"kind": "activity", "inputs": [], "activity_id": act_id}]


def split_rows(nodes: dict[str, dict], config: dict) -> int:
    made = 0
    for nid in config["split_per_vendor"]["items"]:
        n = nodes.get(nid)
        if n is None:
            continue
        out = []
        for s in n["sources"]:
            if s["kind"] == "vendor" and s.get("daily_cap") and len(s.get("vendors") or []) > 1:
                out += [{**json.loads(json.dumps(s)), "vendors": [json.loads(json.dumps(v))]} for v in s["vendors"]]
                made += len(s["vendors"])
            else:
                out.append(s)
        n["sources"] = out
    return made


def discounted_rows(nodes: dict[str, dict], config: dict, warn: list[str]) -> int:
    d, made = config["discounted"], 0
    for o in d["offers"]:
        n = nodes.get(o["item"])
        if n is None:
            continue
        price = [{"node_id": o["currency"], "count": 1}, {"node_id": "item:68063", "count": d["gemstones"]},
                 {"node_id": "currency:2", "count": d["karma"]}]
        if any(g["node_id"] not in nodes for g in price):
            warn.append(f"renown hearts: a cost of {o['container']} is not in this pack; left out")
            continue
        for npc in o["npcs"]:
            std = next((s for s in n["sources"] if s["kind"] == "vendor" and not s.get("offer")
                        and [v["npc"] for v in s.get("vendors") or []] == [npc]), None)
            if std is None or std.get("weekly_cap") != o["weekly_cap"]:
                warn.append(f"renown hearts: {n['name']}: no standard offer of {npc} with {o['weekly_cap']} a week; {o['container']} left out")
                continue
            if any(s.get("offer", {}).get("name") == o["container"] and s["vendors"][0]["npc"] == npc for s in n["sources"]):
                continue
            std.setdefault("cap_group", f"{n['name']}: {npc}")
            v = {**json.loads(json.dumps(std["vendors"][0])), "requires": [config["requirement"]]}
            n["sources"].insert(n["sources"].index(std) + 1, {
                "kind": "vendor", "inputs": json.loads(json.dumps(price)), "output_count": 1, "weekly_cap": o["weekly_cap"],
                "cap_group": std["cap_group"], "vendors": [v], "offer": {"name": o["container"], "count": 1, "contains": 1}})
            made += 1
    return made


def _run(final: dict[str, dict], act_id: str, name: str, page: str, expansion: str, minutes: float, text: str, v: dict | None,
         map_id: int | None) -> dict:
    a = final.setdefault(act_id, {"id": act_id, "yields": [], "_cats": []})   # _cats: no festival to look up
    if "_cats" not in a:
        a["_page"] = page   # the walk's own record: festival tagging goes on reading the heart's page, not the new name
    g = {"text": text, "wiki_url": _url(page)}
    if v and v.get("waypoint_chat_code"):
        g["waypoint_chat_code"] = v["waypoint_chat_code"]
        if v.get("waypoint_name"):
            g["waypoint_name"] = v["waypoint_name"]
    a.update({"name": name, "mode": "pve", "expansion": expansion, "est_minutes": minutes, "max_runs_per_day": 1, "guidance": g})
    mid = map_id or (v or {}).get("map_id")
    if mid:
        a["map_ids"] = [mid]
    return a


def apply(final: dict[str, dict], nodes: dict[str, dict], config: dict = CONFIG) -> tuple[dict, list[str]]:
    warn: list[str] = []
    st = {"split_rows": split_rows(nodes, config), "discounted_rows": discounted_rows(nodes, config, warn),
          "tiered_hearts": 0, "repeatable_hearts": 0, "offers_behind_a_heart": 0}
    minutes, when = config["est_minutes"], config["time_source"]
    by_name = {n["name"]: n["id"] for n in nodes.values()}
    entry: dict[str, dict] = {}
    for v in _entries(nodes):
        entry.setdefault(v["npc"], v)

    for h in config["tiered"]["hearts"]:
        aid, npc = h["activity"], h["npc"]
        if aid not in final and npc not in entry:
            continue   # nothing in this pack uses the heart or its merchant
        loot = dict(h.get("yields") or {})
        for item, count in (h.get("yields_by_name") or {}).items():
            if item in by_name:
                loot[by_name[item]] = count
        if "yields" in h or "yields_by_name" in h:
            names = ", ".join(f"{c:g} {nodes[i]['name']}" for i, c in loot.items() if i in nodes)
            text = f"Renown heart '{h['event']}' ({h['area']}, {h['map']}), once a day" + (f": {names}" if names else "")
            if h["expansion"] == "jw":
                text += ", plus one random piece of unidentified gear or a weapon (not counted)"
            a = _run(final, aid, f"{h['map']}: {h['area']} renown heart", h["event"], h["expansion"], minutes,
                     f"{text} ({minutes} min: {when})", entry.get(npc), h.get("map_id"))
            a["yields"] = [{"node_id": i, "count": c} for i, c in loot.items() if i in nodes]
            for y in a["yields"]:
                _link(nodes, y["node_id"], aid)
        elif aid not in final:
            warn.append(f"renown hearts: {aid} is not in this pack; {npc}'s offers stay open")
            continue
        for v in _entries(nodes):
            if v["npc"] == npc and any(config["requirement"] in r for r in v.get("requires") or []):
                v["heart_activity"] = aid
                st["offers_behind_a_heart"] += 1
        st["tiered_hearts"] += 1

    for place, m in config["repeatable"]["maps"].items():
        for npc in m["npcs"]:
            mine = [v for v in _entries(nodes) if v["npc"] == npc and v.get("map") == place]
            if not mine:
                warn.append(f"renown hearts: {npc} ({place}) sells nothing in this pack")
                continue
            who = re.sub(r" \(Renown Heart NPC\)$", "", npc)
            aid = f"heart:{_slug(place)}:{_slug(who)}"
            _run(final, aid, f"{place}: {who}'s renown heart", npc, m["expansion"], minutes,
                 f"Finish {who}'s renown heart in {place}: it opens this merchant until the daily reset ({minutes} min: {when})", mine[0], None)
            for v in mine:
                v["heart_activity"] = aid
            st["repeatable_hearts"] += 1
            st["offers_behind_a_heart"] += len(mine)
    return st, warn
