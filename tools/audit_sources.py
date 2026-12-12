"""Goal audit facts (owner 2026-11-29; addon repo docs/audit/DATA_HANDOVER.md), from config/audit_sources.json.

Runs after the walk and the other passes (map completion included), on the final nodes and activities:
  walk_roots            (read by build_pack.py, not here) item pages walked like a family after the legendaries:
                        collection prerequisites no tree walks to (DATA_HANDOVER 24, R23)
  reward_steps          steps / step_minutes (and steps_per_day) on every reward source of the listed achievements,
                        applied after extra_nodes so hand-written achievement nodes get theirs too
  reward_inputs         items turned in for an achievement's reward (Lasting Bonds: each bandolier given to Efi
                        for the next): inputs of every reward source of that achievement
  salvage.sources       a salvage source (kind vendor, open_container + salvage) for an item from a box the
                        planner meets as loot (Ball of Dark Energy from the ascended armor and weapon chests);
                        the box becomes a node when the pack has none (its sources come from the overlay's loot)
  salvage.byproducts    a sure extra result on an existing salvage source (Finite Result -> 5 Balls)
  extra_nodes           nodes no tree walks to (Fractal Research Page / Journal, Fractal Encryption, +1 to +10 Agony
                        Infusion, Matrix Cube Key, recipe sheets), with hand-written sources (vendor rows take their NPC
                        entries from vendor_templates; an activity source adds the item to that activity's yields);
                        an entry with achievement_id instead of item_id is an "ach:<id>" achievement node whose
                        reward source is the achievement itself (map masteries, Brandstone Research: DATA_HANDOVER 24)
  recipe_sheets         recipe_sheet = the sheet's node on the craft source of the recipe it teaches (Planner R25)
  source_fixes          sources the walk reads wrongly, dropped by recipe id (a recipe the wiki keeps in a comment)
  vendor_rows           vendor rows the wiki's vendor data lacks (Lady Camilla, the Dragonsblood recipe book) on walked
                        nodes, in place of "other"
  reward_sources        an achievement reward on a walked node (Mist Shard armor from the Dragonfall boxes); replace:
                        true keeps only the reward (the recipes come from the same achievement: first copy from the box)
  vendor_after_activity after_activity on the vendor sources of items whose first copy an activity gives
Missing targets are warnings, never failures.
"""
from __future__ import annotations

import json
import urllib.parse
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "audit_sources.json").read_text(encoding="utf-8"))
WIKI = "https://wiki.guildwars2.com/wiki/"


def _wiki(name: str) -> str:
    return WIKI + urllib.parse.quote(name.replace(" ", "_"))


def _node(nodes: dict[str, dict], item_id: int, name: str, guidance: str, sources: list[dict]) -> dict:
    nid = f"item:{item_id}"
    if nid not in nodes:
        nodes[nid] = {"id": nid, "type": "drop", "name": name, "item_id": item_id, "sources": sources,
                      "guidance": {"wiki_url": _wiki(name), "text": guidance, "waypoint_chat_code": None}}
    return nodes[nid]


def _ach_node(nodes: dict[str, dict], e: dict) -> dict:
    """An achievement as a node of its own (no item reward the plan needs): its reward source is the achievement."""
    nid = f"ach:{e['achievement_id']}"
    if nid not in nodes:
        nodes[nid] = {"id": nid, "type": "achievement", "name": e["name"], "item_id": None,
                      "achievement_id": e["achievement_id"],
                      "sources": [{"kind": "reward", "inputs": [], "achievement_id": e["achievement_id"],
                                   "achievement_name": e["name"], "wiki_page": e.get("wiki_page", e["name"])}],
                      "guidance": {"wiki_url": _wiki(e.get("wiki_page", e["name"])), "text": e["guidance"],
                                   "waypoint_chat_code": None}}
    return nodes[nid]


def apply(final: dict[str, dict], nodes: dict[str, dict]) -> tuple[dict, list[str]]:
    warn: list[str] = []
    st = {"reward_steps": 0, "reward_inputs": 0, "salvage_sources": 0, "salvage_byproducts": 0, "extra_nodes": 0,
          "achievement_nodes": 0, "vendor_after_activity": 0, "activity_yields": 0, "recipe_sheets": 0,
          "source_fixes": 0, "vendor_rows": 0, "reward_sources": 0}

    sv = CONFIG["salvage"]
    for c in sv["sources"]:
        target = nodes.get(f"item:{c['item_id']}")
        if target is None:
            warn.append(f"audit sources: {c['item']} not in this pack; salvage from {c['from']['name']} left out")
            continue
        box = _node(nodes, c["from"]["item_id"], c["from"]["name"], sv["chest_guidance"], [{"kind": "other", "inputs": []}])
        src = {"kind": "vendor", "inputs": [{"node_id": box["id"], "count": 1}], "open_container": True,
               "salvage": True, "output_count": c["output_count"]}
        bp = [{"node_id": f"item:{b['item_id']}", "name": nodes[f"item:{b['item_id']}"]["name"], "count": b["count"]}
              for b in c.get("byproducts", []) if f"item:{b['item_id']}" in nodes]
        if bp:
            src["byproducts"] = bp
        if not any(s.get("salvage") and s["inputs"] == src["inputs"] for s in target["sources"]):
            target["sources"] = [s for s in target["sources"] if s["kind"] != "other"] + [src]
            st["salvage_sources"] += 1
    by_name = {n["name"]: n for n in nodes.values()}
    for b in sv["byproducts"]:
        spirit, salvaged, item = by_name.get(b["source_of"]), by_name.get(b["salvaged"]), nodes.get(f"item:{b['item_id']}")
        if not (spirit and salvaged and item):
            warn.append(f"audit sources: {b['source_of']} / {b['salvaged']} / {b['item']} not all in this pack; byproduct left out")
            continue
        for s in spirit["sources"]:
            if s.get("salvage") and any(i["node_id"] == salvaged["id"] for i in s["inputs"]):
                bp = s.setdefault("byproducts", [])
                if not any(x["node_id"] == item["id"] for x in bp):
                    bp.append({"node_id": item["id"], "name": item["name"], "count": b["count"]})
                    st["salvage_byproducts"] += 1

    for e in CONFIG["extra_nodes"]["nodes"]:
        if e["id"] in nodes:
            continue
        if "achievement_id" in e:
            _ach_node(nodes, e)
            st["achievement_nodes"] += 1
            continue
        srcs = []
        for s in e["sources"]:
            s = json.loads(json.dumps(s))
            if "vendor" in s:   # a hand-written vendor row: the template's NPC entry (or entries)
                v = s.pop("vendor")
                s["vendors"] = [CONFIG["vendor_templates"][x] for x in (v if isinstance(v, list) else [v])]
            if s["kind"] == "activity":   # the activity yields the item (DATA_HANDOVER 21: Matrix Cube Key)
                count = s.pop("yield", 1)
                act = final.get(s["activity_id"])
                if act is None:
                    warn.append(f"audit sources: {e['name']}: activity {s['activity_id']} not in this pack; source left out")
                    continue
                ys = act.setdefault("yields", [])
                if not any(y["node_id"] == e["id"] for y in ys):
                    ys.append({"node_id": e["id"], "count": count})
                    st["activity_yields"] += 1
            srcs.append(s)
        _node(nodes, e["item_id"], e["name"], e["guidance"], srcs or [{"kind": "other", "inputs": []}])
        st["extra_nodes"] += 1

    # DATA_HANDOVER 24: walked nodes the wiki's data gets wrong or incomplete
    for nid, c in CONFIG["source_fixes"]["nodes"].items():
        n = nodes.get(nid)
        if n is None:
            continue
        keep = [x for x in n["sources"] if str(x.get("recipe_id")) not in c["drop_recipe_ids"]]
        if len(keep) != len(n["sources"]):
            n["sources"] = keep or [{"kind": "other", "inputs": []}]
            st["source_fixes"] += 1
    for nid, c in CONFIG["vendor_rows"]["nodes"].items():
        n = nodes.get(nid)
        if n is None:
            continue
        for row in c["rows"]:
            src = {"kind": "vendor", "inputs": [dict(g) for g in row["inputs"]], "output_count": 1,
                   "vendors": [json.loads(json.dumps(CONFIG["vendor_templates"][v])) for v in row["vendors"]]}
            if any(g["node_id"] not in nodes for g in src["inputs"]):
                warn.append(f"audit sources: {c['name']}: a cost of the {row['vendors'][0]} row is not in this pack; row left out")
                continue
            if not any(x["kind"] == "vendor" and x["inputs"] == src["inputs"] for x in n["sources"]):
                n["sources"] = [x for x in n["sources"] if x["kind"] != "other"] + [src]
                st["vendor_rows"] += 1
    for nid, c in CONFIG["reward_sources"]["nodes"].items():
        n = nodes.get(nid)
        if n is None:
            continue
        mine = [x for x in n["sources"] if x["kind"] == "reward" and x.get("achievement_id") == c["achievement_id"]]
        rest = [x for x in n["sources"] if x not in mine and x["kind"] != "other"]
        if not mine:
            mine = [{"kind": "reward", "inputs": [], "achievement_id": c["achievement_id"],
                     "achievement_name": c["achievement_name"], "wiki_page": c.get("wiki_page", c["achievement_name"])}]
            if c.get("steps"):   # step count only: minutes stay the planner's flagged default estimate
                mine[0]["steps"] = c["steps"]
        new = mine + ([] if c.get("replace") else rest)
        if new != n["sources"]:
            n["sources"] = new
            if c.get("guidance"):
                n["guidance"]["text"] = c["guidance"]
            st["reward_sources"] += 1

    # after extra_nodes: hand-written achievement nodes get their steps too (DATA_HANDOVER 24)
    steps = {int(k): v for k, v in CONFIG["reward_steps"]["achievements"].items()}
    seen = set()
    for n in nodes.values():
        for s in n["sources"]:
            v = steps.get(s.get("achievement_id")) if s["kind"] == "reward" else None
            if v:
                s["steps"] = v["steps"]
                s["step_minutes"] = v["step_minutes"]
                if v.get("steps_per_day"):
                    s["steps_per_day"] = v["steps_per_day"]
                seen.add(s["achievement_id"])
                st["reward_steps"] += 1
    for a in sorted(set(steps) - seen):
        warn.append(f"audit sources: achievement {a} ({steps[a]['name']}) is no reward source in this pack")

    # DATA_HANDOVER 24: what an achievement takes in for its reward (each Lasting Bonds bandolier given to Efi)
    for a, c in CONFIG["reward_inputs"]["achievements"].items():
        hit = 0
        for n in nodes.values():
            for s in n["sources"]:
                if s["kind"] == "reward" and s.get("achievement_id") == int(a):
                    for g in c["inputs"]:
                        if g["node_id"] not in nodes:
                            warn.append(f"audit sources: {c['name']}: input {g['node_id']} not in this pack")
                        elif not any(i["node_id"] == g["node_id"] for i in s["inputs"]):
                            s["inputs"].append({"node_id": g["node_id"], "count": g["count"]})
                            st["reward_inputs"] += 1
                    hit += 1
        if not hit:
            warn.append(f"audit sources: achievement {a} ({c['name']}) is no reward source in this pack; inputs left out")

    # DATA_HANDOVER 26: a recipe sheet names the craft it teaches (by API recipe id); not an input (Planner R25).
    # Planner D9 follow-up (c), 2026-12-12: a recipe several sheets teach (Legendary Inscription, the Mystic Curio recipes,
    # Transcendent Crystal, Jar of Luminesce Polish, ...) gets all of them as recipe_sheets (any of these sheets); a
    # recipe one sheet teaches keeps recipe_sheet.
    by_recipe: dict[str, list] = {}
    for c in CONFIG["recipe_sheets"]["sheets"]:
        sheet = f"item:{c['item_id']}"
        if sheet not in nodes:
            warn.append(f"audit sources: {c['item']} not in this pack; recipe {c['recipe_id']} left without its sheet")
            continue
        lst = by_recipe.setdefault(str(c["recipe_id"]), [])
        if sheet not in [x for x, _ in lst]:
            lst.append((sheet, c))
    for rid, lst in by_recipe.items():
        hit = 0
        for n in nodes.values():
            for s in n["sources"]:
                if s["kind"] == "craft" and str(s.get("recipe_id")) == rid:
                    if len(lst) == 1:
                        s["recipe_sheet"] = lst[0][0]
                    else:
                        s["recipe_sheets"] = sorted((x for x, _ in lst), key=lambda v: int(v.split(":")[1]))
                    hit += 1
        st["recipe_sheets"] += hit
        if not hit:
            c = lst[0][1]
            warn.append(f"audit sources: no craft source with recipe {rid} ({c['teaches']}) for {c['item']}")

    for name, c in CONFIG["vendor_after_activity"]["items"].items():
        n = nodes.get(f"item:{c['item_id']}")
        if n is None:
            continue   # no tree of this pack needs it
        if c["activity"] not in final:
            warn.append(f"audit sources: {name}: activity {c['activity']} not in this pack; vendor left ungated")
            continue
        for s in n["sources"]:
            if s["kind"] == "vendor":
                s["after_activity"] = c["activity"]
                st["vendor_after_activity"] += 1
    return st, warn
