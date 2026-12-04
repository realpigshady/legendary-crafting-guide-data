"""Convergences: per-run yields, daily choice chest and weekly achievement (Data request 8, ChatGPT Q35).

``config/convergences.json`` names the three Convergence events and the wiki page each amount comes
from. This module re-reads those pages (``PageStore``, kept in snapshot/wiki-pages, so an offline
rebuild gives the same pack; a page never stored falls back to the config amount with a warning) and:

  per run      sets the event's guaranteed yields to the success table only. The catalog sums every
               guaranteed row of the page, and the pages list the Rift Essence rows again in their
               Failure table (Outer Nayos 37 / 15 / 7 Fine / Masterwork / Rare, Mount Balrior
               24.5 / 10.5 / 3.5). The amount checked is the item's first listing in the Rewards section.
  expansion    SotO / Janthir Wilds / Visions of Eternity (the catalog's prefix rule gave "core").
  choice       the daily choice chest (Outer Nayos: Hero's Choice Chest, pick one; Mount Balrior and
               Nexus of Eternity: Commander's Choice Chest, a vendor panel): one variant per option that is
               a pack node ("<id>:hc-<item>"), in the event's variant group, all sharing one daily cap
               group, as tools/castora.py does for the Castora metas. Options that are not pack nodes
               (Rift Essence Coffer: needs an Unstable Rift Motivation to open) get no variant.
  weekly       the weekly achievement (3 Convergences of that map: 1 Unstable Rift Motivation, then
               1 + 2 Convergence Extractions) as one untimed once-a-week activity "cw:<map>_weekly"
               giving 3 Extractions' guaranteed essence (250 / 100 / 50 each), like the weekly extras
               in config/legendary_insights.json. Its 3 runs are the event's own runs: the planner
               decides how to couple them (HANDOFF Data, request 8).

Not added (no pack node among the contents): the weekly challenge-mode containers (Magnificent /
Marvelous Convergence Extraction), the challenge-mode bonus chests, Unstable Rift Motivation.
"""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import castora as cs

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "convergences.json").read_text(encoding="utf-8"))
MATCHES = {m["wiki"]: m["fast"] for m in json.loads((Path(__file__).resolve().parent.parent / "config" / "activity_matches.json")
                                                     .read_text(encoding="utf-8")).get("matches", []) if m.get("wiki") and m.get("fast")}
_CONTAINS_T = re.compile(r"\{\{\s*contains\s*\|([^{}]*)\}\}", re.IGNORECASE)


def _kv(parts: list[str]) -> dict[str, str]:
    return {k.strip().lower(): v.strip() for k, v in (p.split("=", 1) for p in parts if "=" in p)}


def first_listing(text: str, item: str) -> float | None:
    """The quantity at the item's first {{rewards item}} in the Rewards section (the success / daily table)."""
    for m in cs._ITEM_T.finditer(cs._section(cs._COMMENT.sub("", text))):
        parts = [p.strip() for p in m.group(1).split("|")]
        if parts and cs._norm(parts[0]) == cs._norm(item):
            kv = _kv(parts[1:])
            if kv.get("chance") and kv["chance"].lower() not in ("guaranteed",):
                continue
            return cs._qty(kv.get("qty"))
    return None


def contains(text: str, chance: str) -> dict[str, float]:
    """{{contains|X|qty=N|chance=<chance>}} rows: normalised item -> N."""
    out = {}
    for m in _CONTAINS_T.finditer(cs._COMMENT.sub("", text)):
        parts = [p.strip() for p in m.group(1).split("|")]
        kv = _kv(parts[1:])
        if parts and kv.get("chance", "").lower() == chance.lower():
            out[cs._norm(parts[0])] = cs._qty(kv.get("qty"))
    return out


def tier_items(text: str, achievement: str) -> dict[str, int]:
    """Total per item over the 'tier rewards' of the achievement row named ``achievement`` (or with its id)."""
    body = cs._COMMENT.sub("", text)
    for row in re.split(r"\{\{\s*Achievement table row", body, flags=re.IGNORECASE)[1:]:
        if achievement not in row:
            continue
        tr = re.search(r"\|\s*tier rewards\s*=([^|}]*)", row)
        out: dict[str, int] = {}
        for line in (tr.group(1).splitlines() if tr else []):
            bits = [b.strip() for b in line.split(";")]
            if len(bits) == 3 and bits[2].isdigit():
                out[cs._norm(bits[1])] = out.get(cs._norm(bits[1]), 0) + int(bits[2])
        return out
    return {}


def apply(final: dict[str, dict], nodes: dict[str, dict], store) -> tuple[dict, list[str]]:
    """Corrects the Convergence events in ``final`` and adds their choice variants and weekly activities."""
    warn: list[str] = []
    stats = {"events": 0, "variants": 0, "weekly": 0, "pages_missing": 0}
    by_name = {cs._norm(n["name"]): n for n in nodes.values() if n.get("name")}
    pages = cs._Pages(store)
    ex = CONFIG["extraction"]
    titles = [ex["page"]]
    for c in CONFIG["convergences"].values():
        titles += [c["page"], c["choice"]["page"], c["weekly"]["page"]]
    pages.load(titles)
    stats["pages_missing"] = len(pages.missing)
    for t in sorted(pages.missing):
        warn.append(f"convergences: wiki page '{t}' unavailable: its config amounts are used")

    def checked(page: str, item: str, want: float, got: float | None) -> float:
        if pages.text(page) is None:
            return want
        if got is None:
            warn.append(f"convergences: no {item} on '{page}': config amount {want:g} used")
            return want
        if abs(got - want) > 1e-9:
            warn.append(f"convergences: '{page}' now gives {got:g} {item} (config said {want:g}): page used")
        return got

    def yields(pairs: list[tuple[str, float]]) -> list[dict]:
        out: dict[str, float] = {}
        for item, c in pairs:
            n = by_name.get(cs._norm(item))
            if n is None:
                warn.append(f"convergences: no pack node for '{item}'")
            elif c > 0:
                out[n["id"]] = out.get(n["id"], 0) + c
        return [{"node_id": k, "count": int(v) if v == int(v) else round(v, 4)} for k, v in sorted(out.items())]

    def link(a: dict) -> None:
        for y in a["yields"]:
            srcs = nodes[y["node_id"]]["sources"]
            if not any(x.get("activity_id") == a["id"] for x in srcs):
                srcs[:] = [x for x in srcs if x["kind"] != "other"] + [{"kind": "activity", "inputs": [], "activity_id": a["id"]}]

    # one Convergence Extraction, opened
    ex_text = pages.text(ex["page"])
    ex_got = contains(ex_text, "Guaranteed") if ex_text else {}
    extraction = [(e["item"], checked(ex["page"], e["item"], float(e["expect"]), ex_got.get(cs._norm(e["item"]))))
                  for e in ex["contents"]]

    for aid, c in CONFIG["convergences"].items():
        base = final.get(aid)
        if base is None:
            warn.append(f"convergences: event {aid} is not in the pack (event timer?)")
            continue
        text = pages.text(c["page"])
        own = [(f["item"], checked(c["page"], f["item"], float(f["expect"]), first_listing(text, f["item"]) if text else None))
               for f in c["per_run"]]
        base["yields"] = yields(own)
        base["expansion"] = c["expansion"]
        base["group"] = MATCHES.get(aid, base.get("group", aid))   # the [fast] record's id when matched, so the variants share it
        g = base.setdefault("guidance", {})
        g["text"] = (g.get("text", "").rstrip(".") + "; first run of the day: "
                     + ", ".join(f"{n:g} {i}" for i, n in own) + " (wiki, success rewards; Convergence Mastery doubles the essence)").lstrip("; ")
        link(base)
        stats["events"] += 1

        # daily choice chest: one variant per option that is a pack node
        h = c["choice"]
        ht = pages.text(h["page"])
        opts = {**cs.choice_options(ht), **contains(ht, "Choice")} if ht else {}
        cap = {"id": h["cap_group"], "name": f"{h['chest']} (one a day per account)", "max_runs_per_day": 1}
        for o in h["options"]:
            n = by_name.get(cs._norm(o["item"]))
            if n is None:
                continue
            count = checked(h["page"], o["item"], float(o["expect"]), opts.get(cs._norm(o["item"])))
            v = copy.deepcopy(base)
            v["id"] = f"{aid}:hc-{cs._slug(o['item'])}"
            v["name"] = f"{base['name']} + Choice: {count:g} {o['item']}"
            v["yields"] = yields(own + [(o["item"], count)])
            v["cap_groups"] = [x for x in v.get("cap_groups", []) if x["id"] != cap["id"]] + [cap]
            v["guidance"]["text"] = g["text"] + f"; take {count:g} {o['item']} from the {h['chest']} (once a day per account)"
            v.pop("same_as", None)
            v["_page"] = c["page"]   # festival tagging reads the event page's categories
            final[v["id"]] = v
            link(v)
            stats["variants"] += 1

        # weekly achievement: 3 runs of this Convergence give 3 Convergence Extractions
        w = c["weekly"]
        wt = pages.text(w["page"])
        if wt is not None:
            tiers = tier_items(wt, str(w["achievement_id"])) or tier_items(wt, w["name"].split(": ", 1)[0])
            got = tiers.get(cs._norm("Convergence Extraction"))
            if got is None:
                warn.append(f"convergences: no Convergence Extraction tier rewards for {w['achievement_id']} on '{w['page']}': config used")
            elif got != w["extractions"]:
                warn.append(f"convergences: '{w['page']}' now gives {got} Convergence Extractions for {w['achievement_id']} (config said {w['extractions']}): config used")
        act = {"id": w["id"], "name": w["name"], "_page": c["page"], "mode": "pve", "expansion": c["expansion"], "max_runs_per_week": 1,
               "yields": yields([(i, n * w["extractions"]) for i, n in extraction]),
               "guidance": {"text": (f"Weekly achievement {w['achievement_id']}: complete {w['runs']} {base['name']} "
                                     f"(public or private) this week; tiers give {w['extractions']} Convergence Extractions "
                                     f"(each 250 Fine, 100 Masterwork, 50 Rare Rift Essence) and {w['other']}. "
                                     "The runs themselves are the event's own (wiki)"),
                            "wiki_url": cs._url(w["page"])}}
        final[act["id"]] = act
        link(act)
        stats["weekly"] += 1
    return stats, warn
