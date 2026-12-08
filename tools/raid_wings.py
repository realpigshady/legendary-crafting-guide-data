"""Raid wings as whole activities, and the daily raid bounties (owner 2026-12-04 11:06 and 2026-12-05 09:30;
addon SPEC §6.7 "Activity categories and raid wings").

Players group for a raid by whole wing or for the daily raid bounties, never for one random boss.
The catalog already has one place per wing (``loc:spirit_vale`` ... ``loc:mount_balrior``, Legendary
Insight from config/legendary_insights.json, once a week). ``config/raid_wings.json`` adds to each:

  encounters     the wing's encounters in order: name, ``same_as`` = the project dataset's per-boss
                 record ([fast] raids) where there is one, ``est_minutes`` = its boss fight where known,
                 ``magnetite`` and ``insight`` (its weekly loot), ``step`` for a part that is not an encounter
  yields         Magnetite Shards of a full clear (encounters + the wing's Weekly Raids achievement,
                 wiki 'Magnetite Shard' totals), next to the Legendary Insight already there
  est_minutes    45 for every wing (owner 2026-12-05: average with boss fights, separate events and
                 organising; DRF adjusts it as play is recorded)

The daily raid bounties are a daily activity: four encounters a day, one extra coffer each (1 Legendary
Insight; its Piece of Rare Unidentified Gear is not a pack node), 45 min for all four with group finding
(owner). ``bounty_sets`` lists the four rotations (wiki Template:Raid Bounty week overview/data); the
day's bounty of a set is ``set[day_index(date) % len(set)]`` (``bounties_on``). The bounty coffer is
extra to the encounter's weekly loot, and whichever activity kills a boss first in the week takes that
weekly loot (owner 2026-12-05): a wing run after a bounty kill gets nothing from that boss, a bounty
after the wing run still gets its coffer. That choice is the planner's; the data gives each boss's
weekly loot (``encounters``) and the day's bounties.

Raid challenge modes (owner 2026-12-06 20:46, decision 16 (c); night 2026-12-07 item D1): a wing with at
least one challenge-mode boss (``"cm": true`` in ``encounters``) gets a second row ``<wing id>:cm``, the same
wing with every challenge mote it has switched on: ``wing_minutes`` x ``cm.minutes_factor`` (45 -> 67.5), the
normal wing's yields plus ``cm.per_boss.magnetite`` per CM boss (no extra Legendary Insight), the same
``group`` as the normal wing and a shared weekly cap group (``cap_groups``, one clear a week of either, as
the engine's ``group`` alone only keeps them off the same play day) and, through the ``cm`` id segment, category
CM Raids. Gold, experience and the exotic of a CM kill go into the description only (the normal row has
none of its gold either). Sources: ``cm.sources`` in the config.

With the overlay on, the per-boss [fast] records named in ``encounters`` still come in next to the
wing: the addon has to drop them (or fold them into the wing) before this ships, else a week counts
a boss twice. Nothing here reads the wiki.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "raid_wings.json").read_text(encoding="utf-8"))
MAGNETITE = "currency:28"
INSIGHT = "currency:70"
DAY_RULE = ("day index = day of the year from 0 (1 January), one higher for every date from 1 March in a "
            "non-leap year; a set's bounty that day = set[day index mod set length]; days start 00:00 UTC "
            "(wiki Template:Raid Bounty week overview/data, Template:Day of year index)")


def _fmt(m: float) -> str:
    return f"{m:g}"


def _link(nodes: dict[str, dict], node_id: str, act_id: str) -> None:
    srcs = nodes[node_id]["sources"]
    srcs[:] = [x for x in srcs if x["kind"] != "other"]
    s = {"kind": "activity", "inputs": [], "activity_id": act_id}
    if s not in srcs:
        srcs.append(s)


def day_index(day: dt.date) -> int:
    """The wiki's fixed day-of-year index (0-365): the same month and day give the same index every year."""
    doy = day.timetuple().tm_yday - 1
    leap = day.year % 4 == 0 and (day.year % 100 != 0 or day.year % 400 == 0)
    return doy + 1 if (not leap and doy >= 59) else doy


def bounty_sets() -> list[list[dict]]:
    """The four bounty rotations, each entry {name, activity, same_as?}; checked against the wings."""
    wings = {w["activity"]: {e["name"]: e for e in w["encounters"]} for w in CONFIG["wings"]}
    strikes = CONFIG["bounties"]["strikes"]
    out = []
    for s in CONFIG["bounties"]["sets"]:
        row = []
        for entry in s:
            if len(entry) == 2:
                wing, name = entry
                e = wings[wing][name]          # KeyError = a bounty boss the wing does not list
                row.append({"name": name, "activity": wing, **({"same_as": e["fast"]} if e.get("fast") else {})})
            else:
                act, fast = strikes[entry[0]]
                row.append({"name": entry[0], "activity": act, **({"same_as": fast} if fast else {})})
        out.append(row)
    return out


def bounties_on(day: dt.date) -> list[dict]:
    """The day's four bounty encounters."""
    i = day_index(day)
    return [s[i % len(s)] for s in bounty_sets()]


def wing_rows() -> list[dict]:
    """One summary row per wing; also the config check (shards add up to the wiki totals)."""
    rows = []
    for w in CONFIG["wings"]:
        enc = w["encounters"]
        shards = sum(e["magnetite"] for e in enc) + CONFIG["weekly_achievement_magnetite"]
        if shards != w["magnetite"]:
            raise ValueError(f"raid wings: {w['name']} encounters give {shards} shards, total says {w['magnetite']}")
        rows.append({"wing": w["wing"], "activity": w["activity"], "name": w["name"], "magnetite": w["magnetite"],
                     "insight": sum(e["insight"] for e in enc), "est_minutes": CONFIG["wing_minutes"],
                     "boss_minutes": sum(e["minutes"] for e in enc if e.get("minutes") is not None),
                     "no_boss_time": [e["name"] for e in enc if e.get("minutes") is None and not e.get("step")]})
    return rows


def cm_rows() -> list[dict]:
    """One row per wing with challenge-mode bosses; also the config check (CM shards add up to the wiki's
    '+ All CMs' column)."""
    cm = CONFIG["cm"]
    per = cm["per_boss"]
    rows = []
    for w in CONFIG["wings"]:
        bosses = [e["name"] for e in w["encounters"] if e.get("cm")]
        total = cm["magnetite_totals"].get(str(w["wing"]))
        if not bosses:
            if total:
                raise ValueError(f"raid wings: {w['name']} has no challenge-mode boss, the wiki total says +{total}")
            continue
        extra = per["magnetite"] * len(bosses)
        if extra != total:
            raise ValueError(f"raid wings: {w['name']} challenge modes give {extra} shards, the wiki total says +{total}")
        rows.append({"wing": w["wing"], "activity": w["activity"], "id": w["activity"] + ":cm", "name": w["name"],
                     "bosses": bosses, "magnetite_extra": extra, "gold_extra": per["gold"] * len(bosses),
                     "insight_extra": per["insight"] * len(bosses),
                     "est_minutes": CONFIG["wing_minutes"] * cm["minutes_factor"]})
    return rows


def _apply_cm(final: dict[str, dict], nodes: dict[str, dict]) -> list[str]:
    """The challenge-mode row of each wing that has CM bosses, built from the finished normal wing row."""
    done = []
    by_wing = {w["activity"]: w for w in CONFIG["wings"]}
    per = CONFIG["cm"]["per_boss"]
    for r in cm_rows():
        base = final.get(r["activity"])
        if base is None:
            continue   # already warned for the normal wing
        group = base.setdefault("group", base["id"])
        # `group` keeps the two rows off the same play day; the shared weekly cap keeps them to one a week
        cap = {"id": "raid-wing-" + base["id"].split(":", 1)[1].replace("_", "-"),
               "name": f"{r['name']} weekly clear (normal or challenge mode)", "max_runs_per_week": 1}
        caps = base.setdefault("cap_groups", [])
        if cap not in caps:
            caps.append(cap)
        a = json.loads(json.dumps({k: v for k, v in base.items() if k != "same_as"}))
        a["id"] = r["id"]
        a["name"] = f"{r['name']} (challenge mode)"
        a["group"] = group
        a["encounters"] = [{**e, "cm": True} if e["name"] in r["bosses"] else e for e in a["encounters"]]
        ys = {y["node_id"]: y["count"] for y in a["yields"]}
        if MAGNETITE in ys:
            ys[MAGNETITE] += r["magnetite_extra"]
        if r["insight_extra"]:
            ys[INSIGHT] = ys.get(INSIGHT, 0) + r["insight_extra"]
        a["yields"] = [{"node_id": k, "count": v} for k, v in ys.items()]
        a["max_runs_per_week"] = 1
        a["est_minutes"] = r["est_minutes"]
        w = by_wing[r["activity"]]
        n = len(r["bosses"])
        a["guidance"] = {**a.get("guidance", {}),
                         "text": f"Raid wing {w['wing']}, full clear with the challenge mote on for: {', '.join(r['bosses'])}"}
        a["description"] = (f"Raid wing {w['wing']} with challenge modes, the whole wing once a week instead of the normal "
                            f"run: about {_fmt(r['est_minutes'])} min (the normal 45 min plus half for failed attempts "
                            f"and longer grouping; your own runs adjust it). First clear of the week: "
                            f"{ys.get(MAGNETITE, 0):g} Magnetite Shards ({r['magnetite_extra']} of them from the "
                            f"{n} challenge mode{'s' if n > 1 else ''}) and {ys.get(INSIGHT, 0):g} Legendary Insight; "
                            f"each challenge-mode boss also gives {per['gold']} gold, {per['experience']:,} experience and "
                            f"one exotic weapon or armor piece ({r['gold_extra']} gold in all). A boss already killed "
                            f"this week for a daily bounty gives nothing here.")
        final[a["id"]] = a
        if MAGNETITE in nodes:
            _link(nodes, MAGNETITE, a["id"])
        if INSIGHT in nodes and any(s.get("activity_id") == base["id"] for s in nodes[INSIGHT]["sources"]):
            _link(nodes, INSIGHT, a["id"])
        done.append(a["id"])
    return done


def apply(final: dict[str, dict], nodes: dict[str, dict]) -> tuple[dict, list[str]]:
    """-> (stats, warnings). Idempotent."""
    warn: list[str] = []
    done = []
    by_wing = {w["activity"]: w for w in CONFIG["wings"]}
    for r in wing_rows():
        a = final.get(r["activity"])
        if a is None:
            warn.append(f"raid wings: {r['activity']} ({r['name']}) is not in the pack")
            continue
        w = by_wing[r["activity"]]
        a["encounters"] = [{"name": e["name"], **({"same_as": e["fast"]} if e.get("fast") else {}),
                            **({"est_minutes": e["minutes"]} if e.get("minutes") is not None else {}),
                            "magnetite": e["magnetite"], "insight": e["insight"],
                            **({"step": True} if e.get("step") else {})}
                           for e in w["encounters"]]
        if MAGNETITE in nodes:
            a["yields"] = [y for y in a.get("yields", []) if y["node_id"] != MAGNETITE] + \
                          [{"node_id": MAGNETITE, "count": r["magnetite"]}]
            _link(nodes, MAGNETITE, a["id"])
        ins = next((y["count"] for y in a["yields"] if y["node_id"] == INSIGHT), None)
        if ins != r["insight"]:
            warn.append(f"raid wings: {r['name']} encounters give {r['insight']} Legendary Insight, the pack row {ins}")
        a["max_runs_per_week"] = 1
        a["est_minutes"] = r["est_minutes"]
        parts = ", ".join(e["name"] for e in w["encounters"] if not e.get("step"))
        g = a.setdefault("guidance", {})
        g["text"] = f"Raid wing {w['wing']}, full clear: {parts}"
        a["description"] = (f"Raid wing {w['wing']}, the whole wing once a week: about {_fmt(r['est_minutes'])} min with "
                            f"organising and the events (your own runs adjust it). First clear of the week: "
                            f"{r['magnetite']} Magnetite Shards and {r['insight']} Legendary Insight (with the wing's Weekly "
                            f"Raids achievement); a boss already killed this week for a daily bounty gives nothing here.")
        done.append(r["name"])
    b = CONFIG["bounties"]
    a = final.get(b["activity"])
    if a is None:
        warn.append(f"raid wings: {b['activity']} (daily raid bounties) is not in the pack")
    else:
        sets = bounty_sets()
        for s in sets:
            for e in s:
                if e["activity"] not in final:
                    warn.append(f"raid wings: bounty encounter {e['name']} ({e['activity']}) is not in the pack")
        n = b["encounters_per_day"] * b["insight_per_encounter"]
        a["name"] = b["name"]
        a["yields"] = [y for y in a.get("yields", []) if y["node_id"] != INSIGHT] + [{"node_id": INSIGHT, "count": n}]
        a.pop("max_runs_per_week", None)
        a["max_runs_per_day"] = 1
        a["est_minutes"] = b["minutes"]
        a["bounty_sets"] = sets
        a["bounty_day"] = DAY_RULE
        a["guidance"] = {"text": f"The day's {b['encounters_per_day']} raid bounty encounters (a set rotation of wing "
                                 f"bosses and former strikes): one extra coffer each, {n} Legendary Insight a day "
                                 f"(owner's raid sheet)"}
        a["description"] = (f"The day's {b['encounters_per_day']} raid bounty encounters, about {_fmt(b['minutes'])} min "
                            f"for all of them with group finding (owner): one extra coffer each, {n} Legendary Insight a "
                            f"day, also after the boss's weekly clear. A boss not yet killed this week also gives its "
                            f"weekly loot here, and then nothing in its wing or strike later that week.")
    cm = _apply_cm(final, nodes)
    return {"wings": done, "cm_wings": cm, "bounty_sets": [len(s) for s in CONFIG["bounties"]["sets"]]}, warn
