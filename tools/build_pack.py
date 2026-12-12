#!/usr/bin/env python3
"""Build the Legendary Crafting Guide data pack.

Sources:
  * Official GW2 API (no key)           -> legendary item list, item metadata
  * GW2 wiki via MediaWiki API (api.php) -> Mystic Forge / collection recipes, guidance

Polite by design: one request per second, on-disk cache between runs,
descriptive User-Agent. Never scrapes rendered HTML.

Usage:
  python tools/build_pack.py --out dist            # full build (CI)
  python tools/build_pack.py --out dist --limit 3  # quick local check
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wiki_pack as wp  # noqa: E402
import wiki_sources as wsrc  # noqa: E402
import event_timers as etm  # noqa: E402
import activity_catalog as acat  # noqa: E402
import ls3_currencies as ls3  # noqa: E402
import map_completion  # noqa: E402
import castora  # noqa: E402
import convergences  # noqa: E402
import collection_gifts as cgift  # noqa: E402
import unlock_sources as unl  # noqa: E402
import mirror_routes  # noqa: E402
import vendor_waypoints as vwp  # noqa: E402
import festivals as fest  # noqa: E402
import forge_outcomes as fo  # noqa: E402
import activity_links as alinks  # noqa: E402
import activity_matches as amatch  # noqa: E402
import activity_categories as acats  # noqa: E402
import raid_wings  # noqa: E402
import audit_sources  # noqa: E402
import achievement_progress  # noqa: E402
import envoy_armor  # noqa: E402
import daily_crafts  # noqa: E402
import homestead_refining  # noqa: E402
import laurel_sources  # noqa: E402
import renown_hearts  # noqa: E402
import research_note_gear as rng  # noqa: E402

FORMAT_VERSION = 1
GW2_API = "https://api.guildwars2.com"
WIKI_API = "https://wiki.guildwars2.com/api.php"
USER_AGENT = (
    "LegendaryCraftingGuide-DataPack/0.1 "
    "(+https://github.com/realpigshady/legendary-crafting-guide-data; weekly batch job)"
)
MIN_INTERVAL_S = 1.0
ASK_INTERVAL_S = 2.0        # SMW ask queries are heavier: half the pace
# Owner rule 2026-11-12: the wiki's 403 / 5xx are mostly transient and clear after a few refreshes,
# so each request is tried up to 10 times within about a minute (6 s apart), not backed off for hours.
RETRIES = 10
RETRY_PAUSE_S = 6.0

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config" / "families.json").read_text(encoding="utf-8"))
ARMOR_SETS = json.loads((ROOT / "config" / "armor_sets.json").read_text(encoding="utf-8"))


def armor_set_fields(name: str, item: dict) -> dict:
    """armor_set + weight_class for a piece of a 6-slot legendary armor set (Data 4l); {} otherwise."""
    d = item.get("details", {})
    if item.get("type") != "Armor" or d.get("type") not in ARMOR_SETS["slots"] or d.get("weight_class") not in ("Light", "Medium", "Heavy"):
        return {}
    for prefix, set_name in ARMOR_SETS["prefixes"]:
        if name.startswith(prefix):
            return {"armor_set": set_name, "weight_class": d["weight_class"]}
    return {}


# --------------------------------------------------------------------------- http

class SourceDown(Exception):
    """Source unreachable and no snapshot to fall back on."""


class Http:
    """Fetch with a persistent snapshot.

    Every successful response is written to the snapshot directory, which CI
    commits back to the repo. If a source is down, the last snapshot of that
    URL is used instead (any age) and the hit is recorded as stale.

    Size discipline: page files hold only the response, serialised
    deterministically and rewritten only when content changes, so git stores a
    new blob only for pages that actually changed. Fetch times live in one
    small index.json (file mtimes are useless: git checkout resets them).
    """

    def __init__(self, snapshot_dir: Path, offline: bool = False):
        self.dir = snapshot_dir
        self.dir.mkdir(parents=True, exist_ok=True)
        self.offline = offline
        self._last = 0.0
        self._down_hosts: set[str] = set()
        self.stale: dict[str, int] = {}   # host -> stale hits
        self.fresh: dict[str, int] = {}   # host -> fresh fetches
        self._index_path = self.dir / "index.json"
        self.index: dict[str, float] = (
            json.loads(self._index_path.read_text(encoding="utf-8")) if self._index_path.exists() else {})
        self._used: set[str] = set()

    def _path(self, url: str) -> Path:
        host = urllib.parse.urlparse(url).netloc
        return self.dir / host / f"{hashlib.sha256(url.encode()).hexdigest()}.json"

    def _key(self, path: Path) -> str:
        return path.relative_to(self.dir).as_posix()

    def get_json(self, url: str, max_age_h: float = 24.0):
        host = urllib.parse.urlparse(url).netloc
        path = self._path(url)
        key = self._key(path)
        self._used.add(key)
        fetched_at = self.index.get(key, 0.0)
        if path.exists() and (time.time() - fetched_at) < max_age_h * 3600:
            return json.loads(path.read_text(encoding="utf-8"))["body"]
        if not self.offline and host not in self._down_hosts:
            try:
                data = self._fetch(url)
                path.parent.mkdir(parents=True, exist_ok=True)
                text = json.dumps({"url": url, "body": data}, sort_keys=True, ensure_ascii=False, indent=0)
                if not path.exists() or path.read_text(encoding="utf-8") != text:
                    path.write_text(text, encoding="utf-8")
                self.index[key] = time.time()
                self.fresh[host] = self.fresh.get(host, 0) + 1
                return data
            except Exception as e:  # noqa: BLE001
                # One host failing all retries = treat as down for the rest of the run,
                # so an outage costs one retry cycle, not one per page.
                print(f"  {host} unreachable ({e}); using snapshots for this run", file=sys.stderr)
                self._down_hosts.add(host)
        if path.exists():
            self.stale[host] = self.stale.get(host, 0) + 1
            return json.loads(path.read_text(encoding="utf-8"))["body"]
        raise SourceDown(f"{url}: source down and no snapshot")

    def save_index(self):
        lines = [f"{json.dumps(k)}:{round(v)}" for k, v in sorted(self.index.items())]
        self._index_path.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")

    def prune(self) -> int:
        """Delete snapshot pages this full run did not use. Skipped during outages,
        so a partial run never throws away fallback copies."""
        if self._down_hosts or self.offline:
            return 0
        removed = 0
        for p in self.dir.rglob("*.json"):
            if p == self._index_path or p.name in ("item-flags.json", "item-unlocks.json", "achievement-flags.json", "activity-catalog.json", "map-index.json", rng.SNAPSHOT_NAME) or p.relative_to(self.dir).parts[0] in ("wiki-pages", "wiki-sources"):
                continue   # wiki-pages/ belongs to the PageStore (revision-checked, not URL-keyed)
            key = self._key(p)
            if key not in self._used:
                p.unlink()
                self.index.pop(key, None)
                removed += 1
        return removed

    def get_live(self, url: str):
        """One request, no snapshot (callers keep their own copy, e.g. the wiki PageStore)."""
        host = urllib.parse.urlparse(url).netloc
        if self.offline or host in self._down_hosts:
            raise SourceDown(f"{host} offline for this run")
        try:
            data = self._fetch(url)
        except Exception:
            self._down_hosts.add(host)
            raise
        self.fresh[host] = self.fresh.get(host, 0) + 1
        return data

    def post_live(self, url: str, params: dict):
        """One POST (SMW ask: long queries, kinder to the wiki's cache layer), no snapshot.
        Slower pace; 403/429/5xx retried up to RETRIES times, RETRY_PAUSE_S apart (owner rule 2026-11-12)."""
        host = urllib.parse.urlparse(url).netloc
        if self.offline or host in self._down_hosts:
            raise SourceDown(f"{host} offline for this run")
        body = urllib.parse.urlencode(params).encode()
        for attempt in range(RETRIES):
            wait = ASK_INTERVAL_S - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            req = urllib.request.Request(url, data=body, headers={"User-Agent": USER_AGENT,
                                                                  "Content-Type": "application/x-www-form-urlencoded"})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.loads(r.read().decode("utf-8", errors="replace"))
                self.fresh[host] = self.fresh.get(host, 0) + 1
                return data
            except urllib.error.HTTPError as e:
                if e.code not in (403, 429, 502, 503, 504) or attempt == RETRIES - 1:
                    self._down_hosts.add(host)
                    raise
                print(f"  ask {e.code}, retry in {RETRY_PAUSE_S:g}s (try {attempt + 1}/{RETRIES})", file=sys.stderr)
                time.sleep(RETRY_PAUSE_S)
            except Exception:
                if attempt == RETRIES - 1:
                    self._down_hosts.add(host)
                    raise
                time.sleep(RETRY_PAUSE_S)
            finally:
                self._last = time.monotonic()

    def _fetch(self, url: str):
        wait = MIN_INTERVAL_S - (time.monotonic() - self._last)
        if wait > 0:
            time.sleep(wait)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            for attempt in range(RETRIES):
                try:
                    if attempt:
                        self._last = time.monotonic()
                    with urllib.request.urlopen(req, timeout=30) as r:
                        raw = r.read().decode("utf-8", errors="replace")
                        try:
                            return json.loads(raw)
                        except json.JSONDecodeError:
                            # a maintenance page or bot check instead of the API: say what came back
                            snippet = " ".join(raw[:200].split())
                            raise ValueError(f"HTTP {r.status} {r.headers.get('Content-Type', '?')}, not JSON: {snippet!r}") from None
                except Exception as e:  # noqa: BLE001 - retry any transport error
                    if attempt == RETRIES - 1:
                        raise
                    print(f"  retry {attempt + 1}/{RETRIES} for {url[:160]} in {RETRY_PAUSE_S:g}s: {e}", file=sys.stderr)
                    time.sleep(RETRY_PAUSE_S)   # owner rule: up to 10 tries in about a minute
        finally:
            self._last = time.monotonic()


def wiki(http: Http, **params) -> dict:
    params = {"format": "json", "formatversion": "2", **params}
    return http.get_json(f"{WIKI_API}?{urllib.parse.urlencode(params)}")


# --------------------------------------------------------------------------- wikitext parsing
# (in wiki_pack.py; kept here under the old names)
find_templates = wp.find_templates
parse_recipe = wp.parse_recipe


# --------------------------------------------------------------------------- build

def legendary_items(http: Http) -> list[dict]:
    ids = http.get_json(f"{GW2_API}/v2/legendaryarmory")
    ids = [i["id"] if isinstance(i, dict) else i for i in ids]
    items = []
    for chunk in range(0, len(ids), 200):
        part = ids[chunk:chunk + 200]
        items += http.get_json(f"{GW2_API}/v2/items?ids={','.join(map(str, part))}")
    return items


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def family_members(http: Http, family: dict) -> set[str]:
    titles: set[str] = set()
    cont: dict = {}
    while True:
        res = wiki(http, action="query", list="categorymembers",
                   cmtitle=family["wiki_category"], cmlimit="500", cmnamespace="0", **cont)
        titles |= {m["title"] for m in res.get("query", {}).get("categorymembers", [])}
        if "continue" not in res:
            return titles
        cont = {"cmcontinue": res["continue"]["cmcontinue"]}


def match_family(family: dict, category: set[str], api_names: set[str],
                 resolve=lambda title: None) -> tuple[dict[str, str], list[str]]:
    """Wiki title -> API item name for the family's members, plus warnings.

    Without wiki_titles every category member that is a legendary item counts. With them
    (the wiki has one category for all weapon generations) only those titles count; each is
    matched to the category and the API ignoring case and punctuation (HOPE vs H.O.P.E.);
    a title not in the category is looked up directly (``resolve`` follows redirects)."""
    api = {_norm(n): n for n in api_names}
    if "wiki_titles" not in family:
        return {t: api[_norm(t)] for t in category if _norm(t) in api}, []
    cat = {_norm(t): t for t in category}
    out, warn = {}, []
    for want in family["wiki_titles"]:
        title = cat.get(_norm(want)) or resolve(want)
        if not title:
            warn.append(f"{want}: not in {family['wiki_category']}")
            continue
        if _norm(title) not in api:
            warn.append(f"{title}: no API legendary of that name")
            continue
        out[title] = api[_norm(title)]
    return out, warn


def untradeable_ids(http: Http, ids: list[int]) -> set[int]:
    """Items the Trading Post can't have (account bound / soulbound on acquire).

    Flags are also kept per item in snapshot/item-flags.json: the batches asked for depend
    on how far the walk got, so a URL-keyed snapshot alone misses them when the API is down."""
    path = http.dir / "item-flags.json"
    known: dict[str, bool] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    before = dict(known)
    out: set[int] = set()
    want = sorted(set(ids))
    for i in range(0, len(want), 200):
        part = want[i:i + 200]
        try:
            items = http.get_json(f"{GW2_API}/v2/items?ids={','.join(map(str, part))}", max_age_h=24 * 7)
        except SourceDown:
            items = []
        for it in items if isinstance(items, list) else []:
            known[str(it["id"])] = bool(set(it.get("flags", [])) & {"AccountBound", "SoulbindOnAcquire"})
    for i in want:
        if known.get(str(i)):
            out.add(i)
    if known != before:
        path.write_text(json.dumps(dict(sorted(known.items(), key=lambda kv: int(kv[0]))), indent=0) + "\n", encoding="utf-8")
    return out


def repeatable_achievement_ids(http: Http, ids: list[int]) -> set[int]:
    """Achievements the official API flags ``Repeatable`` (``/v2/achievements`` ``flags``; DATA_HANDOVER 40).

    Kept per id in snapshot/achievement-flags.json, like item-flags.json: the ids asked depend on the
    reward sources this run found, so a URL-keyed snapshot alone misses them when the API is down."""
    path = http.dir / "achievement-flags.json"
    known: dict[str, bool] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    before = dict(known)
    want = sorted(set(ids))
    for i in range(0, len(want), 200):
        part = want[i:i + 200]
        try:
            achs = http.get_json(f"{GW2_API}/v2/achievements?ids={','.join(map(str, part))}", max_age_h=24 * 7)
        except SourceDown:
            achs = []
        for a in achs if isinstance(achs, list) else []:
            known[str(a["id"])] = "Repeatable" in (a.get("flags") or [])
    if known != before:
        path.write_text(json.dumps(dict(sorted(known.items(), key=lambda kv: int(kv[0]))), indent=0) + "\n", encoding="utf-8")
    return {i for i in want if known.get(str(i))}


def item_unlocks(http: Http, ids: list[int]) -> dict[int, dict]:
    """What using an item unlocks (``/v2/items`` ``details``: type, recipe_id, extra_recipe_ids), for recipe sheets.

    Kept per id in snapshot/item-unlocks.json, like item-flags.json: the ids asked depend on the sheets the
    config links, so a URL-keyed snapshot alone misses them when the API is down."""
    path = http.dir / "item-unlocks.json"
    known: dict[str, dict] = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    before = json.loads(json.dumps(known))
    want = sorted(set(ids))
    for i in range(0, len(want), 200):
        part = want[i:i + 200]
        try:
            items = http.get_json(f"{GW2_API}/v2/items?ids={','.join(map(str, part))}", max_age_h=24 * 7)
        except SourceDown:
            items = []
        for it in items if isinstance(items, list) else []:
            d = it.get("details") or {}
            known[str(it["id"])] = {"type": it.get("type"), "details_type": d.get("type"),
                                    "recipe_id": d.get("recipe_id"), "extra_recipe_ids": d.get("extra_recipe_ids", [])}
    if known != before:
        path.write_text(json.dumps(dict(sorted(known.items(), key=lambda kv: int(kv[0]))), indent=0) + "\n", encoding="utf-8")
    return {i: known[str(i)] for i in want if str(i) in known}


def mark_teaches_all(http: Http, nodes: dict) -> tuple[int, list[str]]:
    """``teaches_all: true`` on a recipe sheet's node when one use teaches every recipe linked to it (queue D9,
    DATA_HANDOVER 42; addon Pack.cpp AddRecipeSheets shares one sheet across them). Read from the official API: the
    item's ``details.type`` is ``Unlock`` and its ``recipe_id`` plus ``extra_recipe_ids`` hold every linked recipe
    (Boxes and Sheaves of Recipes, Recipe: Legendary Obsidian Armor). A book where the player chooses one recipe
    (``type`` ``Container``: Dragonsblood Weapon Recipe Book, Recipe: Ascended Inscription) never gets it: one book
    per recipe (owner 2026-12-11 21:08). Only sheets linked to two or more recipes are asked."""
    linked: dict[str, set[int]] = {}
    for n in nodes.values():
        for s in n["sources"]:
            if s.get("recipe_id"):
                for sheet in ([s["recipe_sheet"]] if s.get("recipe_sheet") else []) + list(s.get("recipe_sheets") or []):
                    linked.setdefault(sheet, set()).add(int(s["recipe_id"]))
    several = {sid: r for sid, r in linked.items() if len(r) > 1 and sid in nodes and nodes[sid].get("item_id")}
    api = item_unlocks(http, [nodes[sid]["item_id"] for sid in several])
    marked, warn = 0, []
    for sid, recipes in sorted(several.items()):
        u = api.get(nodes[sid]["item_id"])
        if u is None:
            warn.append(f"teaches_all: {nodes[sid]['name']}: no API answer; one recipe a use")
            continue
        taught = {u["recipe_id"], *(u.get("extra_recipe_ids") or [])}
        if u.get("details_type") == "Unlock" and recipes <= taught:
            nodes[sid]["teaches_all"] = True
            marked += 1
        else:
            warn.append(f"teaches_all: {nodes[sid]['name']}: API {u.get('type')}/{u.get('details_type')} does not teach "
                        f"{sorted(recipes - taught) or sorted(recipes)} at once; one recipe a use")
    return marked, warn


def mark_repeatable_rewards(http: Http, nodes: dict) -> tuple[dict, list[str]]:
    """``repeatable: true`` on every achievement reward source whose achievement the API flags Repeatable
    (DATA_HANDOVER 40: Fractalline Spark's Incursive Investigation: Infinite Recursion, 8814), except those
    config/extra_sources.json ``repeatable_kept_once`` keeps once, each with its reason."""
    keep = {int(k): v for k, v in wp._EXTRA_CFG.get("repeatable_kept_once", {}).items() if not k.startswith("_")}
    srcs = [s for n in nodes.values() for s in n["sources"] if s.get("kind") == "reward" and s.get("achievement_id")]
    flagged = repeatable_achievement_ids(http, [s["achievement_id"] for s in srcs])
    marked, kept, warn = set(), set(), []
    for s in srcs:
        aid = s["achievement_id"]
        if aid not in flagged or s.get("repeatable"):
            continue
        if aid in keep:
            kept.add(aid)
            continue
        s["repeatable"] = True
        marked.add(aid)
    warn += [f"repeatable kept once: {a} is no longer flagged Repeatable by the API; drop it from repeatable_kept_once"
             for a in sorted(set(keep) - flagged)]
    return {"api_repeatable": len(flagged), "marked": sorted(marked), "kept_once": sorted(kept)}, warn


def currency_ids(http: Http) -> dict[str, int]:
    try:
        cur = http.get_json(f"{GW2_API}/v2/currencies?ids=all", max_age_h=24 * 7)
    except SourceDown:
        return {}
    return {c["name"]: c["id"] for c in cur if c.get("name")}


def build(out: Path, cache: Path, limit: int | None, offline: bool = False) -> dict:
    http = Http(cache, offline=offline)
    try:
        return _build(http, out, limit)
    finally:
        # Persist fetch times even if the build aborts, so successful fetches count.
        http.save_index()


def _build(http: Http, out: Path, limit: int | None) -> dict:
    items = legendary_items(http)
    by_name = {i["name"]: i for i in items}
    store = wp.PageStore(http.dir, http.get_live, WIKI_API)
    smw = wsrc.SourceStore(http.dir, lambda params: http.post_live(WIKI_API, params), WIKI_API)
    currencies = currency_ids(http)
    expand = set(CONFIG.get("always_expand", []))

    legendaries, nodes, warnings, acts = [], {}, [], {}
    random_seen: dict[str, list] = {}
    stats: dict[str, dict] = {}
    for fam_id, fam in CONFIG["families"].items():
        if not fam.get("enabled", False):
            continue
        def resolve(title: str) -> str | None:
            try:
                page = store.pages([title]).get(title)
            except wp.WikiDown:
                return None
            return page.title if page else None
        if fam.get("from") == "armory":   # every legendary of these API types, by its wiki page
            want = sorted({i["name"] for i in items if i.get("type") in fam["types"] and i.get("name")})
            try:
                pages = store.pages(want)
            except wp.WikiDown as e:
                raise SourceDown(str(e)) from e
            matched = {pages[n].title: n for n in want if n in pages}
            miss = [f"{n}: no wiki page" for n in want if n not in pages]
        else:
            matched, miss = match_family(fam, family_members(http, fam), set(by_name), resolve)
        warnings += [f"{fam_id}: {w}" for w in miss]
        for w in miss:
            print(f"  {fam_id}: {w}", file=sys.stderr)
        members = sorted(matched)
        # Data 5: a page shared by several API items of one name with no id of its own is a hub over
        # armor weights (Eikasia, Mists-Grasper; Selachimorpha): the recipe / vendor / container facts
        # are on "<title> (light|medium|heavy)", so those subpages are walked too (each has the item id)
        walk_roots = list(members)
        if fam.get("from") == "armory":
            for title in members:
                same = [i for i in items if i.get("name") == matched[title]]
                weights = sorted({(i.get("details") or {}).get("weight_class", "") for i in same} - {""})
                text = pages[matched[title]].text if matched[title] in pages else ""
                if len(same) > 1 and weights and not re.search(r"\|\s*id\s*=\s*\d", text or ""):
                    walk_roots += [f"{title} ({w.lower()})" for w in weights]
        if not members:
            raise SystemExit(f"{fam_id}: 0 legendaries matched — check config/families.json")
        if limit:
            members = members[:limit]
        print(f"{fam_id}: {len(members)} legendaries")
        before = (store.requests, store.bytes, store.fresh)
        try:
            ids = [i["id"] for i in items if i.get("name") in set(matched.values())]
            tree = wp.walk(store, walk_roots, currencies, lambda ids_: untradeable_ids(http, ids_), expand, sources=smw, root_ids=ids)
        except (wp.WikiDown, wsrc.WikiSourcesDown) as e:
            raise SourceDown(str(e)) from e
        for n in tree.nodes.values():
            nodes.setdefault(n["id"], n)
        for a in tree.activities.values():
            acts.setdefault(a["id"], a)
        for k, v in tree.random_seen.items():
            random_seen.setdefault(k, v)
        warnings += [f"{fam_id}: {w}" for w in tree.warnings]
        stats[fam_id] = {"legendaries": len(members), "nodes": len(tree.nodes), "activities": len(tree.activities),
                         "smw_requests": smw.requests, "requests": store.requests - before[0],
                         "bytes": store.bytes - before[1], "pages_downloaded": store.fresh - before[2],
                         "pages_by_depth": tree.pages_by_depth}
        root_of = {n["name"]: n["id"] for n in tree.nodes.values()}
        for title in members:
            # every API item of that name (two items can share one, e.g. Selachimorpha): same tree
            for item in [i for i in items if i.get("name") == matched[title]] or [by_name[matched[title]]]:
                legendaries.append({
                    "id": f"{fam_id}:{item['id']}",
                    "family": fam_id,
                    "name": title,
                    "item_id": item["id"],
                    "root_node_id": f"item:{item['id']}" if f"item:{item['id']}" in tree.nodes else root_of.get(title, f"item:{item['id']}"),
                    "weapon_type": item.get("details", {}).get("type"),
                    # one piece per account (owner 2026-12-11 11:33, DATA_HANDOVER 41): the API item flag
                    **({"unique": True} if "Unique" in (item.get("flags") or []) else {}),
                    **(armor_set_fields(title, item) if fam_id == "armor" else {}),
                })

    # collection prerequisites no legendary tree walks to (DATA_HANDOVER 24, rule R23: Vision's Memory Essence
    # Encapsulator, Astral and Dragonsblood weapons, Banner of the Commander, Mist Shard armor, Reinforced Olmakhan
    # Bandolier): walked like a family, so every recipe, vendor and Trading Post source is the wiki's and the API's
    roots = audit_sources.CONFIG["walk_roots"]["roots"]
    if roots:
        try:
            tree = wp.walk(store, roots, currencies, lambda ids_: untradeable_ids(http, ids_), expand, sources=smw)
        except (wp.WikiDown, wsrc.WikiSourcesDown) as e:
            raise SourceDown(str(e)) from e
        before = len(nodes)
        for n in tree.nodes.values():
            nodes.setdefault(n["id"], n)
        for a in tree.activities.values():
            acts.setdefault(a["id"], a)
        for k, v in tree.random_seen.items():
            random_seen.setdefault(k, v)
        warnings += [f"walk roots: {w_}" for w_ in tree.warnings]
        missing = [r for r in roots if not any(n["name"] == r for n in tree.nodes.values())]
        warnings += [f"walk roots: no node for {r}" for r in missing]
        stats["walk_roots"] = {"roots": len(roots), "walked_nodes": len(tree.nodes), "new_nodes": len(nodes) - before,
                               "activities": len(tree.activities), "missing": missing}
        print(f"walk roots: {stats['walk_roots']}")

    # collection-gated gifts (Data 4o (2)(a)): the collection's items, walked, as the gift's inputs
    cstats, cwarn = cgift.apply(nodes, acts, random_seen, http.get_json, store, smw, currencies,
                                lambda ids_: untradeable_ids(http, ids_), expand)
    stats["collection_gifts"] = cstats
    warnings += cwarn
    for w_ in cwarn:
        print(f"  {w_}", file=sys.stderr)
    print(f"collection gifts: {cstats}")

    # unlock facts the walk misses (Data R1 section 9 step 5): Ad Infinitum's Solutions as the reward of the
    # collection that gives their Proof; Myung-Hee's vendor opened by The Jade Vault and the weekly statuettes
    try:
        rstats, rwarn, fixed = unl.apply_reward_containers(nodes, store, smw)
        vstats, vwarn = unl.apply_vendor_unlocks(nodes, acts, random_seen, http.get_json, store, smw, currencies,
                                                 lambda ids_: untradeable_ids(http, ids_), expand)
    except (wp.WikiDown, wsrc.WikiSourcesDown) as e:
        raise SourceDown(str(e)) from e
    stats["unlock_sources"] = {"reward_containers": rstats, "vendor_unlocks": vstats}
    warnings = [w_ for w_ in warnings if not any(w_.endswith(f"no source: {nm}") for nm in fixed)] + rwarn + vwarn
    for w_ in rwarn + vwarn:
        print(f"  {w_}", file=sys.stderr)
    print(f"unlock sources: {stats['unlock_sources']}")

    # random forge recipes: expected output and byproducts from the wiki's drop research
    try:
        stats["forge_outcomes"], fwarn = fo.apply(nodes, store, random_seen)
    except wp.WikiDown as e:
        raise SourceDown(str(e)) from e
    warnings += fwarn
    fs = stats["forge_outcomes"]
    for nm, v in fs["items"].items():
        print(f"forge outcomes {nm}: {v['sources']} sources, {v['expected_per_unit']}/unit ({v['expected_from']}; "
              f"research {v['research_expected_per_unit']} over {v['attempts']} attempts), {v['byproducts']} byproducts")
    print(f"forge outcomes: no research {fs['no_research']}; random recipes not in the pack (cut as cycles or unreached): {len(fs['not_in_pack'])}")
    for n in nodes.values():
        n.pop("_page_text", None)

    try:
        events = etm.load(store)
    except wp.WikiDown:
        events = None
    if not events:
        warnings.append("event timers: wiki data unavailable, timed events missing from the catalog")
    try:
        catalog = acat.build(events, smw, currencies)
    except wsrc.WikiSourcesDown as e:
        raise SourceDown(str(e)) from e
    # full catalog for other packs (test pack): every activity, every guaranteed yield
    (http.dir / "activity-catalog.json").write_text(
        json.dumps([{k: v for k, v in a.items() if not k.startswith("_")} for a in catalog], ensure_ascii=False, sort_keys=True, indent=0) + "\n",
        encoding="utf-8")
    # one activity per wiki page: places found from item rewards fold into the catalog's entry
    by_page = {a["_page"].lower(): a for a in catalog}
    rename = {}
    for a in acts.values():
        c = by_page.get(a["name"].split(" (")[0].lower())
        if c:
            rename[a["id"]] = c["id"]
            for y in a["yields"]:
                if not any(z["node_id"] == y["node_id"] for z in c["yields"]):
                    c["yields"].append(y)
    final = {a["id"]: a for a in acts.values() if a["id"] not in rename}
    for a in catalog:
        a = {k: v for k, v in a.items() if not k.startswith("_")}
        a["yields"] = [y for y in a["yields"] if y["node_id"] in nodes]   # only what this pack's trees use
        final[a["id"]] = a
    for n in nodes.values():
        for src in n["sources"]:
            if src.get("activity_id") in rename:
                src["activity_id"] = rename[src["activity_id"]]
        n["sources"] = [x for i, x in enumerate(n["sources"]) if x not in n["sources"][:i]]
    for a in final.values():
        for y in a["yields"]:
            srcs = nodes[y["node_id"]]["sources"]
            if not any(x.get("activity_id") == a["id"] for x in srcs):
                srcs[:] = [x for x in srcs if x["kind"] != "other"] + [{"kind": "activity", "inputs": [], "activity_id": a["id"]}]
    # nearest waypoint per vendor (Crafting > Vendor button): wiki area -> API sector -> waypoint
    maps, _ = vwp.load(http.dir, http._fetch, http.offline)   # paced, retried; a failure here doesn't mark the API down
    try:   # owner's per-map LS3 runs (config/ls3_currencies.json); Manfred's boxes and heart vendor bundles from the wiki
        stats["ls3_currencies"] = {"gathering_activities": ls3.apply(final, nodes, maps),
                                  "manfred_sources": ls3.manfred_sources(nodes, smw, currencies, warnings),
                                  "heart_vendor_sources": ls3.heart_vendor_sources(nodes, smw, currencies, warnings),
                                  "insight_activities": ls3.insight_sources(final, nodes)}
    except wsrc.WikiSourcesDown as e:
        raise SourceDown(str(e)) from e
    stats["map_completion"], mcwarn = map_completion.apply(final, nodes, maps)   # per-character map gifts (config/map_completion.json)
    warnings += mcwarn
    # Visions of Eternity daily currency sources, read from the wiki pages config/castora.json names (Data 4o)
    try:
        stats["castora"], cwarn = castora.apply(final, nodes, store, smw, maps)
    except wp.WikiDown as e:
        raise SourceDown(str(e)) from e
    warnings += cwarn
    print(f"castora: {stats['castora']}")
    # Convergences: success-table yields, daily choice chest, weekly achievement (config/convergences.json, Data request 8)
    try:
        stats["convergences"], vwarn = convergences.apply(final, nodes, store)
    except wp.WikiDown as e:
        raise SourceDown(str(e)) from e
    warnings += vwarn
    print(f"convergences: {stats['convergences']}")
    # Magic Mirror routes, owner-measured (config/mirror_routes.json; images are release assets, Data 4o (1b))
    stats["mirror_routes"], mwarn = mirror_routes.apply(final, nodes, maps)
    warnings += mwarn
    print(f"mirror routes: {stats['mirror_routes']}")
    # goal audit facts (config/audit_sources.json, owner 2026-11-29): reward steps, ascended salvage, extra nodes
    stats["audit_sources"], awarn = audit_sources.apply(final, nodes)
    warnings += awarn
    print(f"audit sources: {stats['audit_sources']}")
    # recipe sheets that teach every linked recipe with one use (official API details; queue D9, DATA_HANDOVER 42)
    marked, twarn = mark_teaches_all(http, nodes)
    stats["teaches_all"] = {"sheets": marked}
    warnings += twarn
    print(f"teaches all: {marked} sheets")
    # achievements that count progress (DATA_HANDOVER 34): the runs that count give it, the Recollection opens it
    stats["achievement_progress"], pwarn = achievement_progress.apply(final, nodes)
    warnings += pwarn
    print(f"achievement progress: {stats['achievement_progress']}")
    # Perfected Envoy's first set: the two Envoy collections and the chest they give (owner 2026-12-10)
    stats["envoy_armor"], ewarn = envoy_armor.apply(final, nodes)
    warnings += ewarn
    print(f"envoy armor: {stats['envoy_armor']}")
    # Laurels (DATA_HANDOVER 30): the vault's weekly chest and the Bag of Laurels it sells (config/laurel_sources.json)
    stats["laurel_sources"], lwarn = laurel_sources.apply(final, nodes, store)
    warnings += lwarn
    print(f"laurel sources: {stats['laurel_sources']}")
    # once-a-day crafts (config/daily_crafts.json, API /v2/dailycrafting): one limit per item, shared by its recipes
    stats["daily_crafts"], dwarn = daily_crafts.apply(nodes)
    warnings += dwarn
    print(f"daily crafts: {stats['daily_crafts']}")
    # homestead refining stations: one shared weekly limit each (config/homestead_refining.json, DATA_HANDOVER 33)
    hs_dropped: dict = {}
    stats["homestead_refining"], hwarn = homestead_refining.apply(nodes, out=hs_dropped)
    warnings += hwarn
    print(f"homestead refining: {stats['homestead_refining']}")
    # achievements the official API flags Repeatable (DATA_HANDOVER 40): their reward sources can be earned again
    stats["repeatable_rewards"], rwarn = mark_repeatable_rewards(http, nodes)
    warnings += rwarn
    print(f"repeatable rewards: {stats['repeatable_rewards']}")
    def places(names: list[str]) -> dict[str, list[dict]]:
        try:
            return smw.get("place", names)
        except wsrc.WikiSourcesDown:   # never asked before and the wiki is down: those vendors stay without
            return {}
    stats["vendor_waypoints"] = vwp.annotate(list(nodes.values()), maps, places)
    vw = stats["vendor_waypoints"]
    print(f"vendor waypoints: {vw['with_waypoint']}/{vw['vendors']} vendors ({vw['maps_indexed']} maps indexed)")
    if not maps:
        warnings.append("vendor waypoints: no map index (API down and nothing stored)")
    # daily renown hearts as runs and the offers they open (DATA_HANDOVER 31, 32; publish only with Planner's R31)
    stats["renown_hearts"], hwarn = renown_hearts.apply(final, nodes)
    warnings += hwarn
    print(f"renown hearts: {stats['renown_hearts']}")
    # festivals: windows from each festival page, tags on activities and vendor sources.
    # Catalog entries keep their _page/_cats/_map until here (stripped below).
    festivals, fwarn = fest.windows(store)
    warnings += fwarn
    by_cat = {a["id"]: a for a in catalog}
    tag_acts = [by_cat.get(a["id"], a) for a in final.values()]

    def page_cats(pages: list[str]) -> dict[str, list[dict]]:
        try:
            return smw.get("pagecats", pages)
        except wsrc.WikiSourcesDown as e:   # never asked before and the wiki is down: untagged this run
            warnings.append(f"festivals: page categories unavailable ({e}); festival tags incomplete")
            return {}
    stats["festivals"] = fest.tag(tag_acts, list(nodes.values()), page_cats)
    for a in tag_acts:
        if a.get("festival") and a["id"] in final:
            final[a["id"]]["festival"] = a["festival"]
    # trader names: a vendor merchandise subpage ("Gharr Leadclaw/Bulk Exchanges") names its NPC
    stats["trader_names"] = wsrc.trader_names(list(nodes.values()), page_cats)
    print(f"trader names: {len(stats['trader_names']['renamed'])} merchandise subpages -> their NPC")
    for a in final.values():
        for k in [k for k in a if k.startswith("_")]:
            del a[k]
    # raid wings as whole activities, daily raid bounties as a daily row (config/raid_wings.json, owner
    # 2026-12-04); after the festival tags, which look the bounty row up by its old name
    stats["raid_wings"], rwarn = raid_wings.apply(final, nodes)
    warnings += rwarn
    print(f"raid wings: {stats['raid_wings']}")
    # shared reward caps (config/shared_caps.json) and a short description per activity (F10/F11)
    ncap, cwarn = alinks.apply_caps(final)
    warnings += cwarn
    stats["activity_links"] = {"cap_group_members": ncap, "descriptions": alinks.describe(final)}
    print(f"activity links: {ncap} cap-group members, {stats['activity_links']['descriptions']} descriptions")
    # wiki records that are the same activity as a [fast] overlay record: one group, so one a play day (Data 3b)
    stats["activity_matches"], mwarn = amatch.apply(final)
    warnings += mwarn
    print(f"activity matches: {stats['activity_matches']}")
    # owner's categories (Convergences, Strikes, Raids, Fractals and their CM forms) for the Block list
    stats["activity_categories"], kwarn = acats.apply(final, by_cat)
    warnings += kwarn
    print(f"activity categories: {stats['activity_categories']}")
    nwin = {w["name"]: len(w["windows"]) for w in festivals}
    for f, v in stats["festivals"]["by_festival"].items():
        print(f"festival {f}: {v['activities']} activities, {v['vendor_sources']} vendor sources, {nwin.get(f, 0)} windows")
    for f, n in stats["festivals"]["unknown_festivals"].items():
        warnings.append(f"festivals: vendor requirement names unknown festival '{f}' ({n}x): add it to config/festivals.json")
    # Research Note gear: the crafted gear cheapest per note today, from the official API (SPEC §6.7 daily top 20)
    rn_gear, rwarn, rn_stale = rng.pack_section(http.dir, http.offline)
    warnings += rwarn
    if rn_gear:
        print(f"research note gear: {len(rn_gear['items'])} items, ranked {rn_gear['ranked_at']}")
    act_list = sorted(final.values(), key=lambda a: a["id"])
    timed_n = sum(1 for a in act_list if a.get("est_minutes"))
    print(f"activities: {len(act_list)} ({timed_n} timed, {sum(1 for a in act_list if a['yields'])} with yields for these trees)")
    pack = {
        "format_version": FORMAT_VERSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "legendaries": legendaries,
        "nodes": list(nodes.values()),
        "activities": act_list,   # wiki places/tracks; metas timed from the wiki event timer, the rest by DRF
        "all_legendary_item_ids": sorted(i["id"] for i in items),
        "festivals": festivals,   # windows per festival; sources with "festival" are planned only inside one
        # Hosts that were down this run and served from snapshot instead.
        # The addon shows "wiki data from snapshot" when non-empty.
        "stale_sources": sorted(set(http.stale) | ({"wiki.guildwars2.com"} if store.stale or smw.down else set())
                                | ({"api.guildwars2.com"} if rn_stale else set())),
    }
    # Homestead station upgrades (DATA_HANDOVER 43): facts only, nothing plannable; the addon does not read it yet
    pack["homestead_upgrades"] = homestead_refining.section(hs_dropped)
    if rn_gear:
        pack["research_note_gear"] = rn_gear   # top 20 by cost per note: item id, notes per item, price ranked on
    if smw.down:
        warnings.insert(0, f"STALE: wiki item sources (vendors, achievements, rewards) from snapshot ({smw.stale})")
    if http.stale or store.stale:
        warnings.insert(0, "STALE: served from snapshot for " +
                        ", ".join([f"{h} ({n} pages)" for h, n in sorted(http.stale.items())] +
                                  ([f"wiki pages ({store.stale})"] if store.stale else [])))
    if limit is None:
        removed = http.prune()
        if removed:
            print(f"pruned {removed} unused snapshot pages")
    out.mkdir(parents=True, exist_ok=True)
    body = json.dumps(pack, ensure_ascii=False, separators=(",", ":"))
    (out / "pack.json").write_text(body, encoding="utf-8")
    (out / "pack.json.sha256").write_text(hashlib.sha256(body.encode()).hexdigest() + "  pack.json\n")
    warnings += mirror_routes.copy_assets(out)   # route images beside pack.json (release assets)
    (out / "warnings.txt").write_text("\n".join(warnings) + "\n", encoding="utf-8")
    (out / "stats.json").write_text(json.dumps(stats, indent=1) + "\n", encoding="utf-8")   # per-family size log
    for fam_id, st in stats.items():
        if "nodes" not in st:
            continue
        print(f"{fam_id}: {st['nodes']} nodes, {st['requests']} wiki requests, {st['pages_downloaded']} pages, {st['bytes'] // 1024} KB")
    return pack


def diff_new_legendaries(prev_pack: Path, pack: dict, out: Path) -> list[int]:
    if not prev_pack.exists():
        return []
    prev = set(json.loads(prev_pack.read_text(encoding="utf-8")).get("all_legendary_item_ids", []))
    new = [i for i in pack["all_legendary_item_ids"] if i not in prev]
    if new:
        (out / "new_legendaries.txt").write_text("\n".join(map(str, new)) + "\n")
    return new


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "dist")
    ap.add_argument("--snapshot", type=Path, default=ROOT / "snapshot",
                    help="committed snapshot of every fetched response (fallback when a source is down)")
    ap.add_argument("--previous", type=Path, help="previous pack.json for new-legendary diff")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--offline", action="store_true", help="never hit the network; snapshot only")
    args = ap.parse_args()

    try:
        pack = build(args.out, args.snapshot, args.limit, args.offline)
    except SourceDown as e:
        print(f"ABORT: {e}", file=sys.stderr)
        return 2
    if args.previous:
        new = diff_new_legendaries(args.previous, pack, args.out)
        if new:
            print(f"NEW legendary item ids: {new}")
    print(f"pack: {len(pack['legendaries'])} legendaries, {len(pack['nodes'])} nodes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
