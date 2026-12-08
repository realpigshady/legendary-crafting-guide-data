#!/usr/bin/env python3
"""Research Note gear: the crafted gear cheapest per Research Note, ranked once a day for the pack.

Owner 2026-12-07 16:20 (addon SPEC §6.7 "Research Note gear: daily top 20"): a scheduled data-repo job ranks
crafted gear by cost per Research Note once a day and puts the 20 cheapest in the pack (item id, notes per item,
the price it ranked on), so the list is never more than a day old; the addon keeps pricing those items live.
Candidates and prices come from the official API only (/v2/recipes, /v2/items, /v2/commerce/prices); PEU and
[fast] are never read here.

Notes per item come from a rule by rarity, level and item type (config/research_note_gear.json "notes_rule"),
proven on the PEU averages already on file (tests/fixtures/research_note_gear/peu_averages.json): every rule
value is at or under the PEU average and within 10% of it. The addon tells the player the plan's total notes and
the wallet shows what they really hold, so an approximate value is enough (owner).

Price: what the addon pays for the item (top buy order + 1 copper, else the lowest listing). Items with fewer
than min_sell_quantity listings are left out.

Snapshot: snapshot/research-note-gear.json keeps the cheapest keep_prices candidates (attributes and prices)
and the fetch time; an offline build ranks from it, so the pack's list is the same live and offline.

Usage (the API is reachable from GitHub Actions, not from a chat session):
  tools/research_note_gear.py refresh                      API -> snapshot/research-note-gear.json
  tools/research_note_gear.py rank                         the top list from the snapshot (offline)
  tools/research_note_gear.py patch --pack IN --out DIR    IN with research_note_gear replaced from the snapshot
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "config" / "research_note_gear.json"
SNAPSHOT_NAME = "research-note-gear.json"
GW2_API = "https://api.guildwars2.com"
USER_AGENT = ("LegendaryCraftingGuide-DataPack/0.1 "
              "(+https://github.com/realpigshady/legendary-crafting-guide-data; daily Research Note gear job)")
BATCH = 200            # the API's most ids per request
MIN_INTERVAL_S = 1.0   # data repo manners: 1 s between API calls
RETRIES = 10           # owner rule 2026-11-12: up to 10 tries within about a minute, 6 s apart
RETRY_PAUSE_S = 6.0


def load_config(path: Path = CONFIG_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---- the rule ------------------------------------------------------------------------------------------

def kind_of(item: dict, cfg: dict) -> str | None:
    """'Armor' / 'Weapon' for researchable gear (config kinds), else None (trinkets, back items, toys, bundles)."""
    kinds = cfg["kinds"]
    t = item.get("type")
    if t not in kinds or t == "about":
        return None
    return t if (item.get("details") or {}).get("type") in kinds[t] else None


def notes_for(rarity: str, level: int, kind: str, cfg: dict) -> float | None:
    """Research Notes one item gives on average, by the config rule; None = no value (not ranked)."""
    rule = cfg["notes_rule"]
    if rarity == "Exotic":
        return rule["exotic"].get(kind) if level == rule["exotic_level"] else None
    if rarity in rule["band_rarities"]:
        for band in rule["bands"]:
            if "below_level" not in band or level < band["below_level"]:
                return band["notes"]
    return None


def order_price(buy: int, sell: int) -> int | None:
    """What the addon pays: outbid the top buy order by 1 copper, else the lowest listing; None = no price."""
    if buy and buy > 0:
        return buy + 1
    if sell and sell > 0:
        return sell
    return None


def ranked(rows: list[list], cfg: dict) -> list[dict]:
    """Every row with a notes value, a price and enough listings, cheapest per note first (ties by item id).
    Row: [id, name, rarity, level, kind, buy, sell, sell_quantity]."""
    out = []
    for rid, name, rarity, level, kind, buy, sell, qty in rows:
        notes = notes_for(rarity, level, kind, cfg)
        price = order_price(buy, sell)
        if not notes or price is None or qty < cfg["min_sell_quantity"]:
            continue
        out.append({"id": rid, "name": name, "notes": notes, "price": price, "_cost": price / notes})
    out.sort(key=lambda r: (r["_cost"], r["id"]))
    return out


def section(snap: dict, cfg: dict) -> dict:
    """The pack's research_note_gear: the top N from a snapshot (same live and offline)."""
    top = ranked(snap["rows"], cfg)[: cfg["top"]]
    return {
        "ranked_at": snap["fetched_at"],
        "price_rule": cfg["price_rule"],
        "items": [{k: r[k] for k in ("id", "name", "notes", "price")} for r in top],
    }


# ---- the API -------------------------------------------------------------------------------------------

class Api:
    """Official API client: 1 s between calls, up to 10 tries 6 s apart; 404 on a batch = no valid id in it."""

    def __init__(self, base: str = GW2_API, sleep=time.sleep, opener=urllib.request.urlopen):
        self.base, self._sleep, self._open, self._last, self.calls = base, sleep, opener, 0.0, 0

    def get(self, path: str):
        for attempt in range(RETRIES):
            wait = MIN_INTERVAL_S - (time.monotonic() - self._last)
            if wait > 0:
                self._sleep(wait)
            req = urllib.request.Request(self.base + path, headers={"User-Agent": USER_AGENT})
            try:
                self.calls += 1
                with self._open(req, timeout=60) as r:
                    return json.loads(r.read().decode("utf-8", errors="replace"))
            except urllib.error.HTTPError as e:
                if e.code == 404:   # "all ids provided are invalid": nothing tradeable in this batch
                    return None
                if attempt == RETRIES - 1:
                    raise
            except Exception:  # noqa: BLE001 - transport errors and non-JSON replies are retried
                if attempt == RETRIES - 1:
                    raise
            finally:
                self._last = time.monotonic()
            print(f"  retry {attempt + 1}/{RETRIES} for {path[:120]} in {RETRY_PAUSE_S:g}s", file=sys.stderr)
            self._sleep(RETRY_PAUSE_S)
        raise RuntimeError("unreachable")


def _batches(ids: list[int]):
    for i in range(0, len(ids), BATCH):
        yield ids[i:i + BATCH]


def fetch(get, cfg: dict, fetched_at: str, log=print) -> dict:
    """Candidates and prices from the API -> snapshot dict. get(path) returns parsed JSON or None (404)."""
    gear_types = {t for k, v in cfg["kinds"].items() if k != "about" for t in v}
    recipe_ids = sorted(get("/v2/recipes") or [])
    outputs: set[int] = set()
    for chunk in _batches(recipe_ids):
        for r in get("/v2/recipes?ids=" + ",".join(map(str, chunk))) or []:
            if r.get("type") in gear_types and r.get("output_item_id"):
                outputs.add(r["output_item_id"])
    log(f"research note gear: {len(recipe_ids)} recipes, {len(outputs)} make armor or weapons")
    bad_flags = set(cfg["untradeable_flags"])
    cands: dict[int, list] = {}
    for chunk in _batches(sorted(outputs)):
        for it in get("/v2/items?ids=" + ",".join(map(str, chunk))) or []:
            kind = kind_of(it, cfg)
            if kind and not bad_flags & set(it.get("flags", [])) and notes_for(it["rarity"], it["level"], kind, cfg):
                cands[it["id"]] = [it["id"], it["name"], it["rarity"], it["level"], kind]
    priced = 0
    rows = []
    for chunk in _batches(sorted(cands)):
        for p in get("/v2/commerce/prices?ids=" + ",".join(map(str, chunk))) or []:
            c = cands.get(p.get("id"))
            if not c:
                continue
            priced += 1
            b, s = p.get("buys") or {}, p.get("sells") or {}
            rows.append(c + [int(b.get("unit_price", 0)), int(s.get("unit_price", 0)), int(s.get("quantity", 0))])
    eligible = ranked(rows, cfg)
    keep = {r["id"] for r in eligible[: cfg["keep_prices"]]}
    log(f"research note gear: {len(cands)} tradeable candidates with a notes value, {priced} priced, "
        f"{len(eligible)} with enough listings; snapshot keeps {len(keep)}")
    return {
        "about": "Research Note gear inputs (tools/research_note_gear.py): the cheapest candidates per note with "
                 "their API attributes and prices. Row: [item id, name, rarity, level, kind, top buy order, "
                 "lowest listing, listed quantity] (copper).",
        "fetched_at": fetched_at,
        "counts": {"recipes": len(recipe_ids), "gear_outputs": len(outputs), "candidates": len(cands),
                   "priced": priced, "eligible": len(eligible), "kept": len(keep)},
        "rows": sorted((r for r in rows if r[0] in keep), key=lambda r: r[0]),
    }


# ---- snapshot ------------------------------------------------------------------------------------------

def dumps(snap: dict) -> str:
    """Deterministic text, one row a line (small git diffs)."""
    head = {k: snap[k] for k in ("about", "fetched_at", "counts")}
    rows = ",\n".join(json.dumps(r, ensure_ascii=False) for r in snap["rows"])
    body = json.dumps(head, ensure_ascii=False, indent=1)[:-2]
    return body + ',\n "rows": [\n' + rows + "\n ]\n}\n"


def load(snapshot_dir: Path) -> dict | None:
    p = snapshot_dir / SNAPSHOT_NAME
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def save(snapshot_dir: Path, snap: dict) -> None:
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    (snapshot_dir / SNAPSHOT_NAME).write_text(dumps(snap), encoding="utf-8")


def now_iso() -> str:
    import datetime as dt
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def pack_section(snapshot_dir: Path, offline: bool, cfg: dict | None = None, get=None, log=print):
    """For build_pack: (section or None, warnings, stale). Online: fetch and save the snapshot first; when the
    API fails, the last snapshot stands (stale). Offline: the snapshot only."""
    cfg = cfg or load_config()
    warnings, stale = [], False
    if not offline:
        try:
            save(snapshot_dir, fetch(get or Api().get, cfg, now_iso(), log))
        except Exception as e:  # noqa: BLE001
            stale = True
            warnings.append(f"STALE: Research Note gear from snapshot (API failed: {e})")
    snap = load(snapshot_dir)
    if snap is None:
        warnings.append("research note gear: no snapshot/research-note-gear.json, research_note_gear left out")
        return None, warnings, stale
    sec = section(snap, cfg)
    if len(sec["items"]) < cfg["top"]:
        warnings.append(f"research note gear: only {len(sec['items'])} items ranked (top {cfg['top']})")
    return sec, warnings, stale


def write_pack(pack: dict, out: Path) -> None:
    """pack.json and its .sha256 the way build_pack writes them."""
    out.mkdir(parents=True, exist_ok=True)
    body = json.dumps(pack, ensure_ascii=False, separators=(",", ":"))
    (out / "pack.json").write_text(body, encoding="utf-8")
    (out / "pack.json.sha256").write_text(hashlib.sha256(body.encode()).hexdigest() + "  pack.json\n")


def patch(pack: dict, sec: dict) -> dict:
    """The pack with only research_note_gear replaced (the daily refresh of a published pack)."""
    out = dict(pack)
    out["research_note_gear"] = sec
    return out


def show(sec: dict) -> None:
    print(f"ranked {sec['ranked_at']} ({sec['price_rule']})")
    for i, r in enumerate(sec["items"], 1):
        print(f"{i:2d}. {r['id']:>6} {r['name'][:40]:40} {r['notes']:>4} notes  {r['price']:>7}c  "
              f"{r['price'] / r['notes']:.1f}c a note")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--snapshot", type=Path, default=ROOT / "snapshot")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("refresh", help="API -> snapshot (GitHub Actions)")
    sub.add_parser("rank", help="print the top list from the snapshot")
    p = sub.add_parser("patch", help="replace research_note_gear in a pack from the snapshot")
    p.add_argument("--pack", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    cfg = load_config()
    if args.cmd == "refresh":
        api = Api()
        save(args.snapshot, fetch(api.get, cfg, now_iso()))
        print(f"{api.calls} API calls; wrote {args.snapshot / SNAPSHOT_NAME}")
    snap = load(args.snapshot)
    if snap is None:
        sys.exit(f"no {args.snapshot / SNAPSHOT_NAME}: run refresh (GitHub Actions)")
    sec = section(snap, cfg)
    if args.cmd == "patch":
        pack = json.loads(args.pack.read_text(encoding="utf-8"))
        old = {r["id"] for r in (pack.get("research_note_gear") or {}).get("items", [])}
        write_pack(patch(pack, sec), args.out)
        new = {r["id"] for r in sec["items"]}
        print(f"patched {args.pack} -> {args.out / 'pack.json'}: {len(new - old)} items in, {len(old - new)} out")
    show(sec)
    return 0 if sec["items"] else 1


if __name__ == "__main__":
    sys.exit(main())
