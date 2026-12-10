#!/usr/bin/env python3
"""Lookup cache: wiki and official-API answers kept for reuse (SPEC §3.3 "Project dataset,
sources and cached lookups", owner 2026-12-01).

Every answer is one entry under lookup/<kind>/<xx>/<hash>.json with its request and fetch
date (UTC); lookup/index.json maps each key to its file and fetch date. Public repo: only
answers from the GW2 wiki (MediaWiki / SMW API) and the official GW2 API go in here, never
the project dataset.

Kinds and keys
  page  one wiki page (wikitext, revision, redirect)      page:<Title>
  ask   one SMW #ask query, reply as the wiki returns it   ask:<query>
  api   official API: one entry per id for an id-list     api:/v2/items:19976
        endpoint, one entry per full path otherwise       api:/v2/legendaryarmory
  wiki  any other api.php call, by its sorted params      wiki:{"action": "parse", ...}

Reading (any chat, no network):
  tools/lookup.py page "Gift of Battle" "Mystic Clover"
  tools/lookup.py ask "[[Sells item::Mystic Clover]]|?Has vendor|limit=50"
  tools/lookup.py api /v2/items 19976 19721
  tools/lookup.py wiki action=parse page="Mystic Clover" prop=wikitext
  tools/lookup.py batch questions.json      (a JSON list of requests, see Request below)
A fresh entry (fetched at most --max-age days ago, default 7) is answered from the cache.
Misses and older entries are listed; with --fetch they go to ONE probe job together
(probe-wiki.yml, mode=lookup), the job commits the answers to the branch, this tool pulls
and answers. Without --fetch the tool exits 3 and prints the command that would fetch them.

Runner side (GitHub Actions only, the wiki answers nowhere else):
  tools/lookup.py fetch --requests '<json list>'     fetch and store the given requests
  tools/lookup.py refresh [--max-age 7] [--limit N]  re-fetch every entry older than max-age
Maintenance: tools/lookup.py stats | reindex

Manners (data repo rules): 1 s between wiki page requests (up to 6 titles each), 2 s between SMW asks, 1 s between API calls; each request tried up to 10
times, 6 s apart (owner 2026-11-12)."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ROOT = REPO / "lookup"
INDEX = ROOT / "index.json"
KINDS = ("page", "ask", "api", "wiki")
MAX_AGE_DAYS = 7

WIKI = "https://wiki.guildwars2.com/api.php"
GW2_API = "https://api.guildwars2.com"
UA = "legendary-crafting-guide-data lookup (github.com/realpigshady/legendary-crafting-guide-data)"
GH_REPO = "realpigshady/legendary-crafting-guide-data"
WORKFLOW = "probe-wiki.yml"

# Official API endpoints that take ?ids= and answer one object per id; cached per id.
ID_ENDPOINTS = {
    "/v2/items", "/v2/recipes", "/v2/achievements", "/v2/achievements/categories",
    "/v2/achievements/groups", "/v2/currencies", "/v2/skins", "/v2/minis", "/v2/maps",
    "/v2/commerce/prices", "/v2/commerce/listings", "/v2/legendaryarmory", "/v2/itemstats",
    "/v2/masteries", "/v2/titles", "/v2/novelties", "/v2/mounts/skins", "/v2/gliders",
    "/v2/outfits", "/v2/finishers", "/v2/mailcarriers", "/v2/dyes", "/v2/colors",
    "/v2/continents", "/v2/raids", "/v2/dungeons", "/v2/wvw/abilities", "/v2/pvp/amulets",
    "/v2/wizardsvault/listings", "/v2/wizardsvault/objectives", "/v2/jadebots",
    "/v2/skiffs", "/v2/emotes", "/v2/homestead/decorations", "/v2/homestead/glyphs",
    "/v2/materials", "/v2/stories", "/v2/quests", "/v2/specializations", "/v2/traits",
    "/v2/skills", "/v2/professions", "/v2/legends", "/v2/pets", "/v2/files",
}
PRICE_PATHS = {"/v2/commerce/prices", "/v2/commerce/listings"}  # change by the minute: fresh for 1 hour only
PRICE_MAX_AGE_DAYS = 1 / 24
PAGES_PER_REQUEST = 6  # 50 full pages in one request got HTTP 403 on 2026-12-10, six worked
WIKI_GIVE_UP = 2  # requests in a row that failed all 10 tries: the wiki refuses this runner, the job stops asking it


# ---------------------------------------------------------------- requests and keys

def norm_title(t: str) -> str:
    t = " ".join(t.replace("_", " ").split())
    return t[:1].upper() + t[1:]


def norm_api_path(path: str) -> str:
    path = path.strip()
    if not path.startswith("/"):
        path = "/" + path
    return path.rstrip("/") or "/"


def expand(req: dict) -> list[dict]:
    """A request as the user gives it -> unit requests, each one cache entry.
    Request forms: {"page": "Title"} or {"page": ["T1", "T2"]}; {"ask": "<query>"};
    {"api": "/v2/items", "ids": [1, 2]} or {"api": "/v2/items?ids=1,2"} or {"api": "/v2/legendaryarmory"};
    {"wiki": {<api.php params>}}."""
    if "page" in req:
        titles = req["page"] if isinstance(req["page"], list) else [req["page"]]
        return [{"page": norm_title(t)} for t in titles]
    if "ask" in req:
        return [{"ask": req["ask"].strip()}]
    if "api" in req and "id" in req:  # already a unit (the form dispatch sends to the runner)
        return [{"api": norm_api_path(req["api"]), "id": str(req["id"]).strip()}]
    if "api" in req:
        raw = req["api"].strip()
        path, _, qs = raw.partition("?")
        path = norm_api_path(path)
        q = urllib.parse.parse_qs(qs, keep_blank_values=True)
        ids = []
        if "ids" in q:
            ids += [i for part in q.pop("ids") for i in part.split(",") if i != ""]
        ids += list(req.get("ids") or [])
        if "id" in q and path in ID_ENDPOINTS:
            ids += q.pop("id")
        if ids and path in ID_ENDPOINTS and not q:
            seen, out = set(), []
            for i in ids:
                i = str(i).strip()
                if i and i not in seen:
                    seen.add(i)
                    out.append({"api": path, "id": i})
            return out
        if ids:
            q["ids"] = [",".join(str(i) for i in ids)]
        full = path + ("?" + urllib.parse.urlencode(sorted((k, v[0] if isinstance(v, list) else v) for k, v in q.items())) if q else "")
        return [{"api": full}]
    if "wiki" in req:
        params = {str(k): str(v) for k, v in req["wiki"].items() if k not in ("format", "formatversion")}
        if params.get("action") == "ask" and set(params) == {"action", "query"}:
            return [{"ask": params["query"].strip()}]
        return [{"wiki": dict(sorted(params.items()))}]
    raise ValueError(f"unknown request {req!r}")


def key_of(unit: dict) -> str:
    if "page" in unit:
        return "page:" + unit["page"]
    if "ask" in unit:
        return "ask:" + unit["ask"]
    if "api" in unit:
        return "api:" + unit["api"] + (":" + unit["id"] if "id" in unit else "")
    return "wiki:" + json.dumps(unit["wiki"], sort_keys=True, ensure_ascii=False)


def kind_of(unit: dict) -> str:
    return next(k for k in KINDS if k in unit)


def file_of(key: str) -> Path:
    h = hashlib.sha1(key.encode("utf-8")).hexdigest()
    return ROOT / key.split(":", 1)[0] / h[:2] / f"{h[:20]}.json"


# ---------------------------------------------------------------- store

def now_utc() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t: dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str) -> dt.datetime:
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def load_index() -> dict:
    if INDEX.exists():
        return json.loads(INDEX.read_text(encoding="utf-8"))
    return {}


def save_index(index: dict) -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(dict(sorted(index.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def read_entry(key: str) -> dict | None:
    f = file_of(key)
    if not f.exists():
        return None
    return json.loads(f.read_text(encoding="utf-8"))


def store(index: dict, unit: dict, reply, fetched: dt.datetime, source: str) -> None:
    key = key_of(unit)
    f = file_of(key)
    f.parent.mkdir(parents=True, exist_ok=True)
    entry = {"key": key, "request": unit, "fetched": iso(fetched), "source": source, "reply": reply}
    f.write_text(json.dumps(entry, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    index[key] = {"file": f.relative_to(ROOT).as_posix(), "fetched": iso(fetched)}


def age_days(fetched: str, at: dt.datetime) -> float:
    return (at - parse_iso(fetched)).total_seconds() / 86400


def classify(units: list[dict], index: dict, max_age: float, at: dt.datetime):
    fresh, stale, missing = [], [], []
    for u in units:
        k = key_of(u)
        meta = index.get(k)
        if meta is None or not (ROOT / meta["file"]).exists():
            missing.append(u)
        elif age_days(meta["fetched"], at) > (min(max_age, PRICE_MAX_AGE_DAYS) if u.get("api", "").split("?")[0] in PRICE_PATHS else max_age):
            stale.append(u)
        else:
            fresh.append(u)
    return fresh, stale, missing


# ---------------------------------------------------------------- fetching (runner side)

_last: dict[str, float] = {}


def _pace(lane: str, gap: float) -> None:
    wait = _last.get(lane, 0.0) + gap - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last[lane] = time.monotonic()


def http_get(url: str, lane: str, gap: float) -> bytes:
    last = None
    for attempt in range(10):
        _pace(lane, gap)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 and lane == "api":
                return e.read()  # the API answers unknown ids / paths with 404 + {"text": ...}
            last = e
        except Exception as e:  # noqa: BLE001
            last = e
        if attempt < 9:
            time.sleep(6)
    raise last


_wiki_refused = 0


def wiki_call(params: dict, gap: float) -> dict:
    global _wiki_refused
    if _wiki_refused >= WIKI_GIVE_UP:
        raise RuntimeError(f"not asked: the wiki refused {_wiki_refused} requests in a row")
    url = f"{WIKI}?{urllib.parse.urlencode({'format': 'json', 'formatversion': '2', **params})}"
    try:
        body = http_get(url, "wiki", gap).decode("utf-8", errors="replace")
    except Exception:
        _wiki_refused += 1
        raise
    _wiki_refused = 0
    data = json.loads(body)
    if isinstance(data, dict) and "error" in data:
        raise RuntimeError(f"wiki error: {data['error']}")
    return data


def fetch_pages(titles: list[str], log=print) -> dict[str, dict]:
    """Titles of a request that keeps failing are left out of the answer; the others are still returned."""
    out = {}
    for i in range(0, len(titles), PAGES_PER_REQUEST):
        chunk = titles[i:i + PAGES_PER_REQUEST]
        try:
            data = wiki_call({"action": "query", "prop": "revisions", "rvprop": "content|ids|timestamp",
                              "rvslots": "main", "redirects": "1", "titles": "|".join(chunk)}, 1.0)
        except Exception as e:  # noqa: BLE001
            log(f"pages {chunk[0]} ... {chunk[-1]} failed: {e}")
            continue
        q = data.get("query", {})
        alias = {}
        for n in q.get("normalized", []):
            alias[n["to"]] = alias.get(n["from"], n["from"])
        redirect_from = {}
        for r in q.get("redirects", []):
            redirect_from[r["to"]] = r["from"]
        by_req = {}
        for p in q.get("pages", []):
            title = p.get("title")
            src = redirect_from.get(title, title)
            req = alias.get(src, src)
            rev = (p.get("revisions") or [{}])[0]
            by_req[norm_title(req)] = {
                "title": title,
                "redirected_from": src if src != title else None,
                "missing": bool(p.get("missing") or p.get("invalid")),
                "pageid": p.get("pageid"),
                "revid": rev.get("revid"),
                "timestamp": rev.get("timestamp"),
                "content": ((rev.get("slots") or {}).get("main") or {}).get("content"),
            }
        for t in chunk:
            if t in by_req:
                out[t] = by_req[t]
    return out


def fetch_api(path: str) -> object:
    body = http_get(GW2_API + path, "api", 1.0).decode("utf-8", errors="replace")
    return json.loads(body)


def fetch_api_ids(path: str, ids: list[str]) -> dict[str, object]:
    out = {}
    for i in range(0, len(ids), 200):
        chunk = ids[i:i + 200]
        data = fetch_api(f"{path}?ids={','.join(chunk)}")
        got = {}
        if isinstance(data, list):
            for obj in data:
                if isinstance(obj, dict) and "id" in obj:
                    got[str(obj["id"])] = obj
        for j in chunk:
            out[j] = got.get(j, {"_missing": True, "_reply": data if not isinstance(data, list) else None})
    return out


def fetch_units(units: list[dict], index: dict, log=print) -> list[str]:
    """Fetch and store every unit; returns the keys that failed."""
    failed = []
    at = now_utc
    pages = [u["page"] for u in units if "page" in u]
    if pages:
        try:
            got = fetch_pages(pages, log)
            t = at()
            for title in pages:
                if title in got:
                    store(index, {"page": title}, got[title], t, "wiki")
                else:
                    failed.append("page:" + title)
        except Exception as e:  # noqa: BLE001
            log(f"pages failed: {e}")
            failed += ["page:" + t for t in pages]
    by_path: dict[str, list[str]] = {}
    for u in units:
        if "api" in u and "id" in u:
            by_path.setdefault(u["api"], []).append(u["id"])
    for path, ids in by_path.items():
        try:
            got = fetch_api_ids(path, ids)
            t = at()
            for i in ids:
                store(index, {"api": path, "id": i}, got[i], t, "api")
        except Exception as e:  # noqa: BLE001
            log(f"{path} failed: {e}")
            failed += [f"api:{path}:{i}" for i in ids]
    for u in units:
        try:
            if "ask" in u:
                reply = wiki_call({"action": "ask", "query": u["ask"]}, 2.0)
                store(index, u, reply, at(), "wiki")
            elif "wiki" in u:
                reply = wiki_call(u["wiki"], 1.0)
                store(index, u, reply, at(), "wiki")
            elif "api" in u and "id" not in u:
                store(index, u, fetch_api(u["api"]), at(), "api")
        except Exception as e:  # noqa: BLE001
            log(f"{key_of(u)[:120]} failed: {e}")
            failed.append(key_of(u))
    return failed


def store_probe_reply(params: dict, reply) -> int:
    """probe_wiki.py hook: keep a probe reply in the lookup cache too. Returns entries stored."""
    if not isinstance(params, dict) or "download" in params:
        return 0
    if isinstance(reply, dict) and ("_error" in reply or "_raw" in reply or "error" in reply):
        return 0
    index = load_index()
    t = now_utc()
    n = 0
    if "api" in params:
        units = expand({"api": params["api"]})
        if len(units) == 1 and "id" not in units[0]:
            store(index, units[0], reply, t, "api")
            n = 1
        else:
            got = {str(o["id"]): o for o in reply if isinstance(o, dict) and "id" in o} if isinstance(reply, list) else {}
            for u in units:
                store(index, u, got.get(u["id"], {"_missing": True, "_reply": None}), t, "api")
                n += 1
    else:
        unit = expand({"wiki": params})[0]
        store(index, unit, reply, t, "wiki")
        n = 1
    save_index(index)
    return n


# ---------------------------------------------------------------- local reading

def show(unit: dict, entry: dict, at: dt.datetime, as_json: bool, note: str = "") -> None:
    age = age_days(entry["fetched"], at)
    if as_json:
        print(json.dumps({"key": entry["key"], "fetched": entry["fetched"], "age_days": round(age, 2),
                          "note": note, "reply": entry["reply"]}, ensure_ascii=False))
        return
    print(f"== {entry['key'][:160]}  (fetched {entry['fetched']}, {age:.1f} d{', ' + note if note else ''})")
    r = entry["reply"]
    if "page" in unit and isinstance(r, dict):
        if r.get("missing"):
            print("(no such page)")
        else:
            if r.get("redirected_from"):
                print(f"(redirect to {r['title']})")
            print(r.get("content") or "")
    else:
        print(json.dumps(r, indent=1, ensure_ascii=False))


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True, text=True).stdout.strip()


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout.strip()


def dispatch(units: list[dict], ref: str, wait: bool):
    payload = json.dumps(units, ensure_ascii=False, separators=(",", ":"))
    if len(payload) > 60000:
        sys.exit(f"{len(units)} requests are {len(payload)} chars; a dispatch input holds about 60000. Split them.")
    started = now_utc() - dt.timedelta(seconds=5)
    gh("workflow", "run", WORKFLOW, "--repo", GH_REPO, "--ref", ref, "-f", "mode=lookup", "-f", f"requests={payload}")
    print(f"probe job dispatched on {ref} for {len(units)} request(s)", file=sys.stderr)
    run_id = None
    for _ in range(30):
        time.sleep(4)
        runs = json.loads(gh("api", f"repos/{GH_REPO}/actions/workflows/{WORKFLOW}/runs?event=workflow_dispatch&branch={ref}&per_page=5"))
        for r in runs.get("workflow_runs", []):
            if parse_iso(r["created_at"]) >= started:
                run_id = r["id"]
                break
        if run_id:
            break
    if run_id is None:
        sys.exit("dispatched, but the run did not show up within 2 minutes")
    print(f"run {run_id}", file=sys.stderr)
    if not wait:
        return run_id
    while True:
        r = json.loads(gh("api", f"repos/{GH_REPO}/actions/runs/{run_id}"))
        if r["status"] == "completed":
            print(f"run {run_id}: {r['conclusion']}", file=sys.stderr)
            conclusion = r["conclusion"]
            break
        time.sleep(10)
    git("pull", "--rebase", "--quiet", "origin", ref)
    return conclusion


def answer(reqs: list[dict], args) -> int:
    units = [u for r in reqs for u in expand(r)]
    seen, uniq = set(), []
    for u in units:
        k = key_of(u)
        if k not in seen:
            seen.add(k)
            uniq.append(u)
    at = now_utc()
    index = load_index()
    fresh, stale, missing = classify(uniq, index, args.max_age, at)
    todo = stale + missing
    print(f"lookup: {len(uniq)} asked, {len(fresh)} fresh in cache, {len(stale)} older than {args.max_age:g} d, "
          f"{len(missing)} missing -> {'no runner job' if not todo else str(len(todo)) + ' to fetch'}", file=sys.stderr)
    if todo and args.fetch:
        ref = args.ref or git("rev-parse", "--abbrev-ref", "HEAD")
        for attempt in range(2):  # probe-wiki has one concurrency group: a queued run can be cancelled by a newer one
            if dispatch(todo, ref, wait=True) != "cancelled":
                break
            print("run was cancelled by a newer probe-wiki run; asking once more", file=sys.stderr)
        index = load_index()
        at = now_utc()
        fresh, stale, missing = classify(uniq, index, args.max_age, at)
        todo = stale + missing
        print(f"lookup after fetch: {len(fresh)} fresh, {len(stale)} still old, {len(missing)} still missing", file=sys.stderr)
    for u in uniq:
        k = key_of(u)
        meta = index.get(k)
        if meta is None:
            print(f"== {k[:160]}  (not cached)") if not args.json else print(json.dumps({"key": k, "missing": True}))
            continue
        entry = json.loads((ROOT / meta["file"]).read_text(encoding="utf-8"))
        show(u, entry, at, args.json, "older than max-age" if u in stale else "")
    if todo and not args.fetch:
        print("fetch with: tools/lookup.py --fetch " + " ".join(sys.argv[1:]), file=sys.stderr)
        return 3
    return 0 if not missing else 3


def parse_wiki_params(items: list[str]) -> dict:
    out = {}
    for it in items:
        k, _, v = it.partition("=")
        out[k] = v
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--max-age", type=float, default=MAX_AGE_DAYS, help="days an entry counts as fresh (default 7)")
    ap.add_argument("--fetch", action="store_true", help="send misses and old entries to one probe job, wait, answer")
    ap.add_argument("--ref", help="branch the probe job runs on and commits to (default: current branch)")
    ap.add_argument("--json", action="store_true", help="one JSON line per answer")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("page").add_argument("titles", nargs="+")
    sub.add_parser("ask").add_argument("queries", nargs="+")
    p = sub.add_parser("api")
    p.add_argument("path")
    p.add_argument("ids", nargs="*")
    sub.add_parser("wiki").add_argument("params", nargs="+", help="key=value api.php params")
    sub.add_parser("batch").add_argument("file", help="JSON list of requests ('-' = stdin)")
    p = sub.add_parser("fetch", help="runner: fetch and store requests")
    p.add_argument("--requests", required=True, help="JSON list of requests, or @file")
    p = sub.add_parser("refresh", help="runner: re-fetch entries older than --max-age")
    p.add_argument("--limit", type=int, default=0)
    sub.add_parser("stats")
    sub.add_parser("reindex")
    args = ap.parse_args(argv)

    if args.cmd == "page":
        return answer([{"page": args.titles}], args)
    if args.cmd == "ask":
        return answer([{"ask": q} for q in args.queries], args)
    if args.cmd == "api":
        return answer([{"api": args.path, "ids": args.ids}], args)
    if args.cmd == "wiki":
        return answer([{"wiki": parse_wiki_params(args.params)}], args)
    if args.cmd == "batch":
        text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        return answer(json.loads(text), args)
    if args.cmd == "fetch":
        text = Path(args.requests[1:]).read_text(encoding="utf-8") if args.requests.startswith("@") else args.requests
        units = [u for r in json.loads(text) for u in expand(r)]
        index = load_index()
        failed = fetch_units(units, index)
        save_index(index)
        print(f"fetched {len(units) - len(failed)} of {len(units)}; failed {len(failed)}")
        for k in failed:
            print("FAILED", k[:200])
        return 1 if failed else 0
    if args.cmd == "refresh":
        index = load_index()
        at = now_utc()
        old = sorted((m["fetched"], k) for k, m in index.items() if age_days(m["fetched"], at) > args.max_age)
        if args.limit:
            old = old[:args.limit]
        units = [read_entry(k)["request"] for _, k in old]
        print(f"refresh: {len(index)} entries, {len(units)} older than {args.max_age:g} d")
        failed = fetch_units(units, index) if units else []
        save_index(index)
        print(f"refreshed {len(units) - len(failed)} of {len(units)}; failed {len(failed)}")
        for k in failed:
            print("FAILED", k[:200])
        return 1 if failed else 0
    if args.cmd == "stats":
        index = load_index()
        at = now_utc()
        by = {}
        for k, m in index.items():
            kind = k.split(":", 1)[0]
            s = by.setdefault(kind, [0, 0])
            s[0] += 1
            s[1] += age_days(m["fetched"], at) > MAX_AGE_DAYS
        for kind, (n, old) in sorted(by.items()):
            print(f"{kind}: {n} entries, {old} older than {MAX_AGE_DAYS} d")
        print(f"total {len(index)}")
        return 0
    if args.cmd == "reindex":
        index = {}
        for f in ROOT.glob("*/*/*.json"):
            e = json.loads(f.read_text(encoding="utf-8"))
            index[e["key"]] = {"file": f.relative_to(ROOT).as_posix(), "fetched": e["fetched"]}
        save_index(index)
        print(f"{len(index)} entries")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
