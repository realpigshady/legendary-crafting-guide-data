"""Raid wings as whole activities, and the daily raid bounties (owner 2026-12-04 11:06; addon SPEC §6.7
"Activity categories and raid wings").

Players group for a raid by whole wing or for the daily raid bounties, never for one random boss.
The catalog already has one place per wing (``loc:spirit_vale`` ... ``loc:mount_balrior``, Legendary
Insight from config/legendary_insights.json, once a week). ``config/raid_wings.json`` adds to each:

  encounters     the wing's encounters in order: name, ``same_as`` = the project dataset's per-boss
                 record ([fast] raids) where there is one, ``est_minutes`` where a time is known,
                 ``magnetite`` (weekly shards), ``step`` for a part that is not an encounter
  yields         Magnetite Shards of a full clear (encounters + the wing's Weekly Raids achievement,
                 wiki 'Magnetite Shard' totals), next to the Legendary Insight already there
  est_minutes    the sum of the encounter times, only when every encounter has one; otherwise the
                 wing stays untimed (DRF times it) and the missing encounters are reported as gaps

The daily raid bounties become a daily activity: four encounters a day, one extra coffer each
(1 Legendary Insight; its Piece of Rare Unidentified Gear is not a pack node), 45 min for all four
with group finding (owner). It replaces the weekly total row of config/legendary_insights.json.

With the overlay on, the per-boss [fast] records named in ``encounters`` still come in next to the
wing: the addon has to drop them (or fold them into the wing) before this ships, else a week counts
a boss twice. Nothing here reads the wiki.
"""
from __future__ import annotations

import json
from pathlib import Path

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "raid_wings.json").read_text(encoding="utf-8"))
MAGNETITE = "currency:28"
INSIGHT = "currency:70"


def _fmt(m: float) -> str:
    return f"{m:g}"


def _link(nodes: dict[str, dict], node_id: str, act_id: str) -> None:
    srcs = nodes[node_id]["sources"]
    srcs[:] = [x for x in srcs if x["kind"] != "other"]
    s = {"kind": "activity", "inputs": [], "activity_id": act_id}
    if s not in srcs:
        srcs.append(s)


def wing_rows() -> list[dict]:
    """One summary row per wing: encounters, time (None when a gap), gaps. Also the config check."""
    rows = []
    for w in CONFIG["wings"]:
        enc = w["encounters"]
        shards = sum(e["magnetite"] for e in enc) + CONFIG["weekly_achievement_magnetite"]
        if shards != w["magnetite"]:
            raise ValueError(f"raid wings: {w['name']} encounters give {shards} shards, total says {w['magnetite']}")
        gaps = [e["name"] for e in enc if e.get("minutes") is None and not e.get("step")]
        timed = sum(e["minutes"] for e in enc if e.get("minutes") is not None)
        rows.append({"wing": w["wing"], "activity": w["activity"], "name": w["name"], "magnetite": w["magnetite"],
                     "boss_minutes": timed, "est_minutes": None if gaps else timed, "gaps": gaps,
                     "steps": [e["name"] for e in enc if e.get("step")]})
    return rows


def apply(final: dict[str, dict], nodes: dict[str, dict]) -> tuple[dict, list[str]]:
    """-> (stats, warnings). Idempotent."""
    warn: list[str] = []
    timed, untimed = [], []
    by_wing = {w["activity"]: w for w in CONFIG["wings"]}
    for r in wing_rows():
        a = final.get(r["activity"])
        if a is None:
            warn.append(f"raid wings: {r['activity']} ({r['name']}) is not in the pack")
            continue
        w = by_wing[r["activity"]]
        a["encounters"] = [{"name": e["name"], **({"same_as": e["fast"]} if e.get("fast") else {}),
                            **({"est_minutes": e["minutes"]} if e.get("minutes") is not None else {}),
                            "magnetite": e["magnetite"], **({"step": True} if e.get("step") else {})}
                           for e in w["encounters"]]
        if MAGNETITE in nodes:
            a["yields"] = [y for y in a.get("yields", []) if y["node_id"] != MAGNETITE] + \
                          [{"node_id": MAGNETITE, "count": r["magnetite"]}]
            _link(nodes, MAGNETITE, a["id"])
        a["max_runs_per_week"] = 1
        parts = ", ".join(e["name"] + (f" {_fmt(e['minutes'])} min" if e.get("minutes") is not None else
                                       (" (not timed)" if not e.get("step") else ""))
                          for e in w["encounters"])
        ins = next((y["count"] for y in a["yields"] if y["node_id"] == INSIGHT), None)
        reward = f"{r['magnetite']} Magnetite Shards" + (f" and {_fmt(ins)} Legendary Insight" if ins else "")
        g = a.setdefault("guidance", {})
        if r["est_minutes"] is not None:
            a["est_minutes"] = r["est_minutes"]
            timed.append(r["name"])
            when = f"about {_fmt(r['est_minutes'])} min of boss time (the walk between bosses not included)"
        else:
            a.pop("est_minutes", None)
            untimed.append(r["name"])
            when = (f"{_fmt(r['boss_minutes'])} min of boss time known, no time for {', '.join(r['gaps'])}: "
                    f"your own runs (DRF) time the wing")
        g["text"] = f"Raid wing {w['wing']}, full clear: {parts}"
        a["description"] = (f"Raid wing {w['wing']}, the whole wing once a week: {when}. First clear of the week: "
                            f"{reward} (with the wing's Weekly Raids achievement).")
    b = CONFIG["bounties"]
    a = final.get(b["activity"])
    if a is None:
        warn.append(f"raid wings: {b['activity']} (daily raid bounties) is not in the pack")
    else:
        n = b["encounters_per_day"] * b["insight_per_encounter"]
        a["name"] = b["name"]
        a["yields"] = [y for y in a.get("yields", []) if y["node_id"] != INSIGHT] + [{"node_id": INSIGHT, "count": n}]
        a.pop("max_runs_per_week", None)
        a["max_runs_per_day"] = 1
        a["est_minutes"] = b["minutes"]
        a["guidance"] = {"text": f"The day's {b['encounters_per_day']} raid bounty encounters (a set rotation of wing "
                                 f"bosses and former strikes): one extra coffer each, {n} Legendary Insight a day "
                                 f"(owner's raid sheet)"}
        a["description"] = (f"The day's {b['encounters_per_day']} raid bounty encounters, about {_fmt(b['minutes'])} min "
                            f"for all of them with group finding (owner): one extra coffer each, {n} Legendary "
                            f"Insight a day. The encounters' own weekly loot is on their wings and strikes.")
    return {"timed_wings": timed, "untimed_wings": untimed}, warn
