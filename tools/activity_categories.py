"""Activity categories (owner 2026-12-04; addon SPEC §6.7 "Activity categories and raid wings").

Every pack activity carries at most one ``category`` from the owner's list: Convergences, CM
Convergences, Strikes, CM Strikes, Raids, CM Raids, Fractals, CM Fractals, Festivals (owner
2026-12-05). Anything else has no
``category`` field. The addon's Block list uses it for its mass exclusion toggles (owner 2026-12-05
11:16): a toggle excludes any and all activities of its kind however the data splits them (whole
wings, single raid bosses and daily raid bounties are all Raids), so every such activity must carry
it; a place that must stay reachable (Mistlock Observatory and the Fractals of the Mists gathering
area, where the fractal vendors are) carries none. It is a
new field, not ``group`` (``group`` is the duplicate-activity group, tools/activity_matches.py).

Rules, first match wins (``config/activity_categories.json``):

  none         ids that look like a category but are not (a wiki sandbox page, the two fractal vendor hubs)
  festival     an activity with a festival tag (tools/festivals.py) = Festivals, first
  ids          one id, one category (Forsaken Thicket, raid bounties)
  raid lists   config/legendary_insights.json: ``wings`` = Raids, ``strikes`` = Strikes
  prefixes     id starts with (``evt:public-con:``, ``cw:`` = Convergences)
  place type   the wiki location type of a catalog place (Raid = Raids, Fractal = Fractals)

An id with a ``cm`` segment (``evt:public-con:nexus_of_eternity:cm:hc-...``) takes the CM
category of its base ("CM Convergences"). A catalog place of type Raid that neither raid list
names gets Raids and a warning, so a new raid encounter is sorted into Raids or Strikes by hand.

Nothing here reads the wiki.
"""
from __future__ import annotations

import json
from pathlib import Path

_CFG = Path(__file__).resolve().parent.parent / "config"
CONFIG = json.loads((_CFG / "activity_categories.json").read_text(encoding="utf-8"))
INSIGHTS = json.loads((_CFG / "legendary_insights.json").read_text(encoding="utf-8"))
CATEGORIES = CONFIG["categories"]
RAID_LISTS = {**{w["activity"]: "Raids" for w in INSIGHTS["wings"]},
              **{s["activity"]: "Strikes" for s in INSIGHTS["strikes"]}}


def _cm(aid: str, cat: str) -> str:
    """'CM <category>' when the id has a `cm` segment and the list has that CM category."""
    if "cm" in aid.split(":")[1:] and ("CM " + cat) in CATEGORIES:
        return "CM " + cat
    return cat


def _base(aid: str) -> str:
    """The id without its `cm` segment and what follows (`loc:hall_of_chains:cm` -> `loc:hall_of_chains`)."""
    parts = aid.split(":")
    return ":".join(parts[:parts.index("cm", 1)]) if "cm" in parts[1:] else aid


def category_of(aid: str, place_types: list[str] | None = None,
                festival: str | None = None) -> tuple[str | None, str | None]:
    """-> (category or None, warning or None) for one activity id; ``place_types`` = the wiki
    location types of the catalog place (``loc:`` records), if any; ``festival`` = its festival tag."""
    if aid in CONFIG["none"]:
        return None, None
    if festival:
        return CONFIG["festival"], None
    if aid in CONFIG["ids"]:
        return _cm(aid, CONFIG["ids"][aid]), None
    if aid in RAID_LISTS:
        return _cm(aid, RAID_LISTS[aid]), None
    base = _base(aid)
    if base in RAID_LISTS:   # a raid wing's challenge-mode row (`loc:<wing>:cm`, tools/raid_wings.py): CM Raids
        return _cm(aid, RAID_LISTS[base]), None
    for pre, cat in CONFIG["prefixes"].items():
        if aid.startswith(pre):
            return _cm(aid, cat), None
    for t in place_types or []:
        cat = CONFIG["place_types"].get(t)
        if cat:
            warn = None
            if cat == "Raids":
                warn = (f"activity categories: {aid} is a wiki Raid place in neither raid list of "
                        f"config/legendary_insights.json: Raids for now, sort it into wings or strikes")
            return _cm(aid, cat), warn
    return None, None


def apply(final: dict[str, dict], catalog: dict[str, dict]) -> tuple[dict, list[str]]:
    """Write ``category`` on each activity of ``final`` (dropped where none applies).
    ``catalog`` = catalog entries by id, still holding ``_types``. -> (stats, warnings). Idempotent."""
    warn: list[str] = []
    counts: dict[str, int] = {c: 0 for c in CATEGORIES}
    for aid, a in final.items():
        cat, w = category_of(aid, (catalog.get(aid) or {}).get("_types"), a.get("festival"))
        if w:
            warn.append(w)
        if cat:
            a["category"] = cat
            counts[cat] += 1
        else:
            a.pop("category", None)
    for aid in sorted(set(RAID_LISTS) | set(CONFIG["ids"])):
        if aid not in final:
            warn.append(f"activity categories: {aid} is listed but not in the pack")
    return {"by_category": counts, "none": len(final) - sum(counts.values())}, warn
