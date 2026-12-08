"""Laurel sources (DATA_HANDOVER 30, Data D5, owner 2026-12-08 23:18).

Laurels (currency:3) had no source in the pack, only the wallet. Every way the game gives them
today is in config/laurel_sources.json with the wiki page each amount is read from:

  - the Wizard's Vault weekly objectives (activity ``wv_weekly``, once a week): the Weekly
    Completion Chest's Laurels. The addon adds the same activity at run time with the vault's
    Astral Acclaim (src/ui/Estimate.cpp AddVault); the pack gives it the Laurels only, under the
    same id, so the two are one activity once the addon merges them (HANDOFF, Planner).
  - Bag of Laurels (fine, item 68314): opened for its Laurel. The pack adds the bag and what it
    holds; the vault listing that sells it for Astral Acclaim is added by the addon at run time
    from the account's vault (with the account's season limit), never by the pack.

Sources left out are listed in the config's ``left_out`` with the reason."""

import json
import re
import urllib.parse
from pathlib import Path

import wiki_pack as wp

CONFIG = json.loads((Path(__file__).resolve().parent.parent / "config" / "laurel_sources.json").read_text(encoding="utf-8"))
WIKI = "https://wiki.guildwars2.com/wiki/"
LAUREL = "currency:3"
_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_CONTAINS = re.compile(r"\{\{\s*contains\s*\|([^{}]*)\}\}", re.IGNORECASE)
_LAUREL_T = re.compile(r"\{\{\s*laurel\s*\|\s*(\d+)\s*\}\}", re.IGNORECASE)


def _url(page: str) -> str:
    return WIKI + urllib.parse.quote(page.replace(" ", "_"))


def _norm(s: str) -> str:
    s = re.sub(r"[^a-z0-9]", "", s.lower())
    return s[:-1] if s.endswith("s") else s


def _contents(text: str) -> str:
    """The page's Contents section (level 2), or '' when it has none."""
    m = re.search(r"^==\s*Contents\s*==\s*$", text, re.MULTILINE)
    if not m:
        return ""
    end = re.search(r"^==[^=].*?==\s*$", text[m.end():], re.MULTILINE)
    return text[m.end():m.end() + end.start()] if end else text[m.end():]


def contained(text: str, item: str) -> float:
    """Guaranteed amount of ``item`` a container page's Contents give, one line at a time:
    {{contains|<item>|qty=N}} (no qty = 1), or a guaranteed bag on the line whose note names the
    amount ({{contains|Bag of Laurels (10 laurels)}} <small>(Contains {{laurel|10}})</small>)."""
    total = 0.0
    for line in _contents(_COMMENT.sub("", text)).splitlines():
        for m in _CONTAINS.finditer(line):
            parts = [p.strip() for p in m.group(1).split("|")]
            kv = {k.strip().lower(): v.strip() for k, v in (p.split("=", 1) for p in parts[1:] if "=" in p)}
            if kv.get("chance") and kv["chance"].lower() != "guaranteed":
                continue
            if _norm(parts[0]) == _norm(item):
                q = re.fullmatch(r"\s*(\d+)\s*", kv.get("qty", "1"))
                total += float(q.group(1)) if q else 0.0
            elif _norm(item) == _norm("Laurel"):
                note = _LAUREL_T.search(line[m.end():])
                if note:
                    total += float(note.group(1))
    return total


def apply(final: dict[str, dict], nodes: dict[str, dict], store) -> tuple[dict, list[str]]:
    """Adds the Laurel sources to ``final`` (activities by id) and ``nodes``. -> (stats, warnings)."""
    warn: list[str] = []
    stats = {"activities": 0, "containers": 0, "pages_missing": 0}
    laurel = nodes.get(LAUREL)
    if laurel is None:   # no tree needs Laurels: nothing to source
        return stats, warn
    titles = [a["page"] for a in CONFIG["activities"]] + [c["page"] for c in CONFIG["containers"]]
    got: dict[str, str] = {}
    for t in dict.fromkeys(titles):
        try:
            got.update({k: p.text for k, p in store.pages([t]).items()})
        except wp.WikiDown:
            pass
    for t in sorted(set(titles) - set(got)):
        stats["pages_missing"] += 1
        warn.append(f"laurel sources: wiki page '{t}' unavailable: its config amount is used")

    def amount(page: str, f: dict) -> float:
        want = float(f["expect"])
        text = got.get(page)
        if text is None:
            return want
        have = contained(text, f["item"])
        if have <= 0:
            warn.append(f"laurel sources: no guaranteed {f['item']} on '{page}': config amount {want:g} used")
            return want
        if abs(have - want) > 1e-9:
            warn.append(f"laurel sources: '{page}' now gives {have:g} {f['item']} (config said {want:g}): page used")
        return have

    def add_source(node: dict, src: dict) -> None:
        keep = [s for s in node["sources"] if s["kind"] != "other"]
        if src not in keep:
            keep.append(src)
        node["sources"][:] = keep

    for a in CONFIG["activities"]:
        if a["id"] in final:
            warn.append(f"laurel sources: activity '{a['id']}' already in the pack: left as it is")
            continue
        n = sum(amount(a["page"], f) for f in a["facts"] if f["item"] == "Laurel")
        act = {"id": a["id"], "name": a["name"], "mode": a["mode"], "expansion": a["expansion"],
               "est_minutes": a["est_minutes"], "max_runs_per_week": a["max_runs_per_week"],
               "yields": [{"node_id": LAUREL, "count": int(n) if float(n).is_integer() else round(n, 4)}],
               "guidance": {"text": a["guidance"], "wiki_url": _url(a["wiki_page"])},
               "_cats": []}   # never a festival: no page categories to ask (festivals.tag; stripped before the pack)
        final[a["id"]] = act
        add_source(laurel, {"kind": "activity", "inputs": [], "activity_id": a["id"]})
        stats["activities"] += 1
    for c in CONFIG["containers"]:
        nid = f"item:{c['item_id']}"
        if nid not in nodes:
            # the vault listing that sells it is the addon's (AddVault, run time): the pack holds the bag only
            nodes[nid] = {"id": nid, "type": "drop", "name": c["name"], "item_id": c["item_id"],
                          "sources": [{"kind": "other", "inputs": []}],
                          "guidance": {"wiki_url": _url(c["page"]), "text": c["guidance"], "waypoint_chat_code": None}}
        n = sum(amount(c["page"], f) for f in c["facts"] if f["item"] == "Laurel")
        out = int(n) if float(n).is_integer() and n >= 1 else 0
        if not out:
            warn.append(f"laurel sources: '{c['page']}' gives {n:g} Laurels: not a whole number, left out")
            continue
        add_source(laurel, {"kind": "vendor", "inputs": [{"node_id": nid, "count": 1}], "open_container": True,
                            "output_count": out})
        stats["containers"] += 1
    return stats, warn
