"""Convergences: per-run yields, challenge mode, daily choice chest and weekly achievement
(Data request 8, ChatGPT Q35; checked against the wiki 2026-12-04).

``config/convergences.json`` names the three Convergence events and the wiki page each amount comes
from. This module re-reads those pages (``PageStore``, kept in snapshot/wiki-pages, so an offline
rebuild gives the same pack; a page never stored falls back to the config amount with a warning) and:

  per run      sets the event's guaranteed yields to the success rewards: the daily Spirit Shard and
               the map meta reward's Rift Essence at the Convergence Mastery amount (25-50 / 10-20 /
               5-10; mastery bonuses are counted, SPEC §6 as for Castora). The catalog summed every
               guaranteed row of the page, and the pages list the essence rows again in their Failure
               table (Outer Nayos had 37 / 15 / 7, Mount Balrior 24.5 / 10.5 / 3.5). The amount checked
               is the item's first listing in the Rewards section (the success table), with the
               "N with [[Convergence Mastery]]" note when there is one.
  expansion    SotO / Janthir Wilds / Visions of Eternity (the catalog's prefix rule gave "core").
  challenge    one CM run a day, "<id>:cm": the run's daily and meta rewards plus the Gold, Silver
  mode         and Bronze chests (tiers are cumulative, once a day per boss). The boss is random per
               instance, so Gold is the average over the boss sizes the map rotates (config weights);
               Nexus of Eternity's Gold chest has no contents on the wiki, so its row assumes the large
               size (config "gold_assumed", night D4 2026-12-09). The guidance names the map's weekly
               challenge-mode achievement and its rewards, checked against its tier rewards. A CM
               needs a private instance (the opener spends an Unstable Rift Motivation; joining is
               free): no start times, 20 minutes (the Gold objective). In the event's variant group,
               so a plan runs one Convergence of a map a day (normal or CM). A map whose CM row has
               "emit": false in the config gets none. Outer Nayos and Mount Balrior were held that way
               on 2026-12-04 and came back on 2026-12-05, matched in config/activity_matches.json to the
               overlay's averaged CM record (one per map, the boss random per instance).
  choice       the daily choice chest (Outer Nayos: Hero's Choice Chest, pick one; Mount Balrior and
               Nexus of Eternity: Commander's Choice Chest, a vendor panel), once a day per account:
               one variant per option that is a pack node ("<id>:hc-<item>", and "<id>:cm:hc-<item>" for
               the CM run), all sharing one daily cap group, as tools/castora.py does for the Castora
               metas. Options that are not pack nodes (Rift Essence Coffer) get no variant. Rows with a
               [fast] record (Outer Nayos, Mount Balrior, normal and CM) get none: that record already holds
               the chest (the addon takes the goal's option) and carries the run's gold value; variants in
               its group would push it out of the daily run (gate 2026-12-04: Gen 2 Cheapest +60-80 g).
  weekly       the weekly achievement (3 Convergences of that map: 1 Unstable Rift Motivation, then
               1 + 2 Convergence Extractions) as one untimed once-a-week activity "cw:<map>_weekly":
               3 Extractions (250 / 100 / 50 each) plus one Rift Essence Coffer (every run's bonus
               chest gives one) opened with that Motivation (guaranteed 25-50 / 10-20 / 5-10), like
               the weekly extras in config/legendary_insights.json. Its 3 runs are the event's own
               runs: the planner decides how to couple them (HANDOFF Data, request 8).

Not added (no pack node among the guaranteed contents): the weekly challenge-mode containers
(Magnificent / Marvelous Convergence Extraction: 2 gold, Thimbles of Liquid Karma, gear and chance
drops; Marvelous always holds one armor token of 20, by its drop-rate page; checked night D4 2026-12-09,
config cm_weekly_containers: the only pack node among them, Supreme Rune of Holding, is a rare chance
drop and no input of anything in the pack), the gear boxes, the
coffers of later runs (each needs a Motivation), the one-time achievements.
"""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import castora as cs

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "convergences.json").read_text(encoding="utf-8"))
_MATCH_ROWS = [m for m in json.loads((Path(__file__).resolve().parent.parent / "config" / "activity_matches.json")
                                      .read_text(encoding="utf-8")).get("matches", []) if m.get("wiki") and m.get("fast")]
MATCHES = {m["wiki"]: m.get("group", m["fast"]) for m in _MATCH_ROWS}   # wiki id -> variant group
FAST_OF = {m["wiki"]: m["fast"] for m in _MATCH_ROWS}                    # wiki id -> the [fast] record it copies
_CONTAINS_T = re.compile(r"\{\{\s*contains\s*\|([^{}]*)\}\}", re.IGNORECASE)
_MASTERY = re.compile(r"(\d+(?:\s*-\s*\d+)?)\s*with\s*(?:\[\[)?Convergence Mastery", re.IGNORECASE)


def _kv(parts: list[str]) -> dict[str, str]:
    return {k.strip().lower(): v.strip() for k, v in (p.split("=", 1) for p in parts if "=" in p)}


def qty(raw: str | None) -> float:
    """'12-25' -> 18.5 (midpoint, SPEC §3.3); '2-5, 10' -> 3.5 (the usual range; the rare jackpot is
    a chance drop); missing -> 1."""
    return cs._qty(raw.split(",")[0] if raw else raw)


def first_listing(text: str, item: str, mastery: bool = True) -> float | None:
    """The guaranteed quantity at the item's first {{rewards item}} in the Rewards section (the success
    / daily table); with ``mastery`` the "N with [[Convergence Mastery]]" amount when the line gives one.
    A listing noted as a failure reward (``notes=Failure``) is never the success amount: since revid
    3223941 (2026-12-08) the Nexus of Eternity page lists its map meta tiers in one table, failure tiers
    first (Tier 2: 8 Fine, 3 Masterwork, guaranteed), so with ``mastery`` the first line that carries the
    Convergence Mastery note wins over an earlier plain listing."""
    found = []   # (has the mastery note, amount), in page order
    for line in cs._section(cs._COMMENT.sub("", text)).splitlines():
        for m in cs._ITEM_T.finditer(line):
            parts = [p.strip() for p in m.group(1).split("|")]
            if not parts or cs._norm(parts[0]) != cs._norm(item):
                continue
            kv = _kv(parts[1:])
            if kv.get("chance") and kv["chance"].lower() != "guaranteed":
                continue
            if kv.get("notes", "").strip().lower().startswith("failure"):
                continue
            mm = _MASTERY.search(line) if mastery else None
            found.append((bool(mm), qty(mm.group(1).replace(" ", "")) if mm else qty(kv.get("qty"))))
    if not found:
        return None
    return next((v for has, v in found if has), found[0][1])


def contains(text: str, chance: str) -> dict[str, float]:
    """{{contains|X|qty=N|chance=<chance>}} rows: normalised item -> N (first row per item)."""
    out = {}
    for m in _CONTAINS_T.finditer(cs._COMMENT.sub("", text)):
        parts = [p.strip() for p in m.group(1).split("|")]
        kv = _kv(parts[1:])
        if parts and kv.get("chance", "").lower() == chance.lower():
            out.setdefault(cs._norm(parts[0]), qty(kv.get("qty")))
    return out


def gold_sizes(text: str) -> dict[str, dict[str, float]]:
    """Convergence Challenge Mode: Gold page: the ';'-headed sections (daily completion of ...) ->
    first boss named in the heading -> guaranteed contents."""
    out: dict[str, dict[str, float]] = {}
    head = None
    for line in cs._COMMENT.sub("", text).splitlines():
        if line.startswith(";"):
            head = line
            out[head] = {}
        elif head and line.startswith("=="):
            head = None
        elif head:
            out[head].update(contains(line, "Guaranteed"))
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
    """Corrects the Convergence events in ``final`` and adds their CM, choice and weekly activities."""
    warn: list[str] = []
    stats = {"events": 0, "cm": 0, "variants": 0, "weekly": 0, "pages_missing": 0}
    by_name = {cs._norm(n["name"]): n for n in nodes.values() if n.get("name")}
    pages = cs._Pages(store)
    ex, cof, ch = CONFIG["extraction"], CONFIG["coffer"], CONFIG["cm_chests"]
    titles = [ex["page"], cof["page"], ch["gold_page"], ch["silver_page"], ch["bronze_page"]]
    for c in CONFIG["convergences"].values():
        titles += [c["page"], c["choice"]["page"], c["weekly"]["page"]]
        if c["cm"].get("weekly"):
            titles.append(c["cm"]["weekly"]["page"])
    titles = list(dict.fromkeys(titles))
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

    def read(page: str, rows: list[dict], got: dict[str, float]) -> list[tuple[str, float]]:
        return [(r["item"], checked(page, r["item"], float(r["expect"]), got.get(cs._norm(r["item"])))) for r in rows]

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

    def text_of(pairs: list[tuple[str, float]]) -> str:
        return ", ".join(f"{n:g} {i}" for i, n in pairs)

    def cm_weekly_text(cw: dict | None) -> str:
        """The weekly challenge-mode achievement in words (its containers are not counted: config cm_weekly_containers),
        checked against the achievement's tier rewards on its wiki page."""
        if not cw:
            return ""
        wt = pages.text(cw["page"])
        if wt is not None:
            tiers = tier_items(wt, cw["name"])
            for item, want in ((cw["container"], cw["containers"]), ("Piece of Rare Unidentified Gear", cw["gear"])):
                got = tiers.get(cs._norm(item))
                if got != want:
                    warn.append(f"convergences: '{cw['page']}' gives {got} {item} for {cw['achievement_id']} (config said {want}): config used")
        n = cw["unique_bosses"]
        return (f". Weekly: {cw['name']} (achievement {cw['achievement_id']}, "
                + ("a challenge-mode clear" if n == 1 else f"{n} different challenge-mode bosses") + f" in a week) gives {cw['containers']} {cw['container']} and {cw['gear']} "
                "Pieces of Rare Unidentified Gear; each container holds 2 gold, 2 Thimbles of Liquid Karma and two random drops, "
                "mostly gear" + (", plus one armor token" if cw["container"].startswith("Marvelous") else "")
                + ": not counted in this plan (no legendary material; gold and karma are not counted on Convergence rows)")

    def total(*groups: list[tuple[str, float]], weight: float = 1.0) -> list[tuple[str, float]]:
        out: dict[str, float] = {}
        for g in groups:
            for i, n in g:
                out[i] = out.get(i, 0) + n * weight
        return list(out.items())

    # containers read once
    t = pages.text(ex["page"])
    extraction = read(ex["page"], ex["contents"], contains(t, "Guaranteed") if t else {})
    t = pages.text(cof["page"])
    coffer = read(cof["page"], cof["contents"], contains(t, "Guaranteed") if t else {})
    t = pages.text(ch["silver_page"])
    silver = read(ch["silver_page"], ch["silver"], contains(t, "Guaranteed") if t else {})
    t = pages.text(ch["bronze_page"])
    bronze = read(ch["bronze_page"], ch["bronze"], contains(t, "Guaranteed") if t else {})
    t = pages.text(ch["gold_page"])
    sections = gold_sizes(t) if t else {}
    gold = {}
    for size, g in ch["gold_sizes"].items():
        sec = next((v for k, v in sections.items() if g["marker"] in k), None)
        if t is not None and sec is None:
            warn.append(f"convergences: no '{g['marker']}' section on '{ch['gold_page']}': config amounts used")
        gold[size] = read(ch["gold_page"], g["contents"], sec or {})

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
        base["group"] = MATCHES.get(aid, base.get("group", aid))   # the [fast] record's group when matched, so every row of the map shares it
        g = base.setdefault("guidance", {})
        g["text"] = (g.get("text", "").rstrip(".") + "; first run of the day: " + text_of(own)
                     + " (wiki success rewards, Rift Essence at the Convergence Mastery amount)").lstrip("; ")
        link(base)
        stats["events"] += 1

        # one CM run a day: the run's own rewards + Gold (average over the bosses) + Silver + Bronze
        cm = c["cm"]
        if not cm.get("emit", True):   # config says why (a [fast] record models this map's CM for now)
            choice_rows = ((base, own),)
        else:
            choice_rows = None
        # Gold averaged over the boss sizes (weights sum to 1); empty when the map's Gold has no known contents
        gold_avg = [(i, round(sum(dict(gold[s]).get(i, 0) * wgt for s, wgt in cm["gold"].items()), 4))
                    for i in dict.fromkeys(i for s in cm["gold"] for i, _ in gold[s])]
        cm_pairs = total(own, gold_avg, silver, bronze)
        act = copy.deepcopy(base)
        act.update({"id": cm["id"], "name": base["name"] + " (challenge mode)", "est_minutes": cm["est_minutes"],
                    "yields": yields(cm_pairs), "_page": c["page"]})
        for k in ("starts_utc", "same_as", "description"):
            act.pop(k, None)
        act["guidance"] = {"text": (f"Challenge mode in a private instance (the opener spends an Unstable Rift Motivation; "
                                    f"joining a squad's CM is free), {cm['est_minutes']} min ({cm['minutes_why']}). "
                                    f"First CM run of the day: {text_of(cm_pairs)}: the run's rewards, then the Gold, "
                                    f"Silver and Bronze chests (cumulative, once a day per boss); Gold "
                                    + (cm["gold_text"] if cm.get("gold_assumed") and cm["gold"]
                                       else f"averaged over the bosses ({cm['why']})" if cm["gold"] else f"not counted ({cm['why']})")
                                    + " (wiki)" + cm_weekly_text(cm.get("weekly"))),
                           "wiki_url": g.get("wiki_url") or cs._url(c["page"])}
        if g.get("waypoint_chat_code"):
            act["guidance"]["waypoint_chat_code"] = g["waypoint_chat_code"]
        if choice_rows is None:
            final[act["id"]] = act
            link(act)
            stats["cm"] += 1
            choice_rows = ((base, own), (act, cm_pairs))

        # daily choice chest: one variant per option that is a pack node, for the normal and the CM run
        h = c["choice"]
        ht = pages.text(h["page"])
        opts = {**cs.choice_options(ht), **contains(ht, "Choice")} if ht else {}
        cap = {"id": h["cap_group"], "name": f"{h['chest']} (one a day per account)", "max_runs_per_day": 1}
        for o in h["options"]:
            if by_name.get(cs._norm(o["item"])) is None:
                continue
            count = checked(h["page"], o["item"], float(o["expect"]), opts.get(cs._norm(o["item"])))
            for row, pairs in choice_rows:
                if FAST_OF.get(row["id"]):
                    # Outer Nayos / Mount Balrior: the [fast] record (normal, averaged CM) already holds this
                    # chest and the addon takes the goal's option. A variant in its group without the record's
                    # gold value would push the record out of the daily run, and as a merged copy its unpicked
                    # options (Titan Amber / Ore) would turn into guaranteed extras. No variant then; with the
                    # overlay off these maps plan without the chest (an undercount).
                    continue
                v = copy.deepcopy(row)
                v["id"] = f"{row['id']}:hc-{cs._slug(o['item'])}"
                v["name"] = f"{row['name']} + Choice: {count:g} {o['item']}"
                v["yields"] = yields(total(pairs, [(o["item"], count)]))
                v["cap_groups"] = [x for x in v.get("cap_groups", []) if x["id"] != cap["id"]] + [cap]
                v["guidance"]["text"] = row["guidance"]["text"] + f"; take {count:g} {o['item']} from the {h['chest']} (once a day per account)"
                v.pop("same_as", None)
                v["_page"] = c["page"]   # festival tagging reads the event page's categories
                final[v["id"]] = v
                link(v)
                stats["variants"] += 1

        # weekly achievement: 3 runs of this Convergence give 1 Unstable Rift Motivation and 3 Convergence Extractions
        w = c["weekly"]
        wt = pages.text(w["page"])
        if wt is not None:
            tiers = tier_items(wt, str(w["achievement_id"])) or tier_items(wt, w["name"].split(": ", 1)[0])
            for item, want in (("Convergence Extraction", w["extractions"]), ("Unstable Rift Motivation", 1)):
                got = tiers.get(cs._norm(item))
                if got != want:
                    warn.append(f"convergences: '{w['page']}' gives {got} {item} for {w['achievement_id']} (config said {want}): config used")
        weekly = total([(i, n * w["extractions"]) for i, n in extraction], coffer)
        wk = {"id": w["id"], "name": w["name"], "_page": c["page"], "mode": "pve", "expansion": c["expansion"], "max_runs_per_week": 1,
              "yields": yields(weekly),
              "guidance": {"text": (f"Weekly achievement {w['achievement_id']}: complete {w['runs']} {base['name']} "
                                    f"(public or private, normal or challenge mode) this week: {text_of(weekly)}. "
                                    f"Tiers give {w['extractions']} Convergence Extractions (each 250 Fine, 100 Masterwork, "
                                    f"50 Rare Rift Essence) and {w['other']}, used here to open one Rift Essence Coffer "
                                    "from a run's bonus chest (guaranteed 25-50 / 10-20 / 5-10). The runs themselves are the event's own (wiki)"),
                           "wiki_url": cs._url(w["page"])}}
        final[wk["id"]] = wk
        link(wk)
        stats["weekly"] += 1
    return stats, warn
