"""Research Note gear: daily top 20 (tools/research_note_gear.py, addon SPEC §6.7)."""
import copy
import io
import json
import sys
import urllib.error
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import research_note_gear as rng  # noqa: E402

CFG = rng.load_config()
PEU = json.loads((ROOT / "tests/fixtures/research_note_gear/peu_averages.json").read_text(encoding="utf-8"))["items"]


# ---- the notes rule, proven on the PEU averages on file -----------------------------------------------

@pytest.mark.parametrize("g", PEU, ids=lambda g: g["name"])
def test_rule_at_or_under_each_peu_average_within_10_percent(g):
    kind = rng.kind_of({"type": g["type"], "details": {"type": g["details_type"]}}, CFG)
    assert kind == g["type"]
    est = rng.notes_for(g["rarity"], g["level"], kind, CFG)
    assert est is not None
    assert est <= g["peu_notes"], "the rule must never count more notes than the item gives on average"
    assert est >= 0.9 * g["peu_notes"]


def test_rule_values():
    n = lambda r, lv, k="Armor": rng.notes_for(r, lv, k, CFG)  # noqa: E731
    assert n("Exotic", 80) == 75 and n("Exotic", 80, "Weapon") == 45
    assert n("Exotic", 68) is None                        # exotic below 80: no average on file
    assert n("Fine", 29) == 1 and n("Fine", 30) == 3 and n("Fine", 39) == 3 and n("Fine", 40) == 5
    assert n("Masterwork", 80) == 5 and n("Rare", 80, "Weapon") == 5 and n("Basic", 10) == 1
    assert n("Ascended", 80) is None and n("Legendary", 80) is None and n("Junk", 5) is None


def test_kinds_are_armor_and_weapons_only():
    k = lambda t, d: rng.kind_of({"type": t, "details": {"type": d}}, CFG)  # noqa: E731
    assert k("Armor", "Coat") == "Armor" and k("Armor", "HelmAquatic") == "Armor"
    assert k("Weapon", "LongBow") == "Weapon" and k("Weapon", "Trident") == "Weapon"
    assert k("Weapon", "Toy") is None and k("Weapon", "LargeBundle") is None
    assert k("Trinket", "Amulet") is None and k("Back", None) is None and k("about", None) is None


def test_ranked_on_the_lowest_listing():
    assert rng.listing_price(150) == 150   # buy now; the top buy order is not used (vendor-floor bids rarely fill)
    assert rng.listing_price(0) is None


# ---- ranking -------------------------------------------------------------------------------------------

ROWS = [
    # id, name, rarity, level, kind, top buy order, lowest listing, listed
    [1, "Fine Coat", "Fine", 40, "Armor", 24, 40, 500],             # 40 / 5 = 8.0 a note
    [2, "Exotic Mantle", "Exotic", 80, "Armor", 299, 400, 50],      # 400 / 75 = 5.3
    [3, "Exotic Sword", "Exotic", 80, "Weapon", 299, 400, 50],      # 400 / 45 = 8.9
    [4, "Thin Listing", "Exotic", 80, "Armor", 1, 2, 3],            # 2 / 75: too few listed
    [5, "No Buy Order", "Fine", 30, "Armor", 0, 12, 40],            # 12 / 3 = 4.0
    [6, "Nothing Listed", "Fine", 40, "Armor", 30, 0, 0],           # a buy order alone is not a price
    [7, "Exotic Level 70", "Exotic", 70, "Armor", 1, 2, 999],       # no notes value
    [8, "Floor Bid", "Fine", 40, "Armor", 3, 40, 100],              # 8.0, ties 1: the 3-copper bid is ignored
]


def test_ranked_cheapest_per_note_first_ties_by_id():
    r = rng.ranked(ROWS, CFG)
    assert [x["id"] for x in r] == [5, 2, 1, 8, 3]
    assert r[1]["price"] == 400 and r[1]["notes"] == 75


def test_section_top_n_and_fields():
    cfg = dict(CFG, top=2)
    sec = rng.section({"fetched_at": "2026-12-08T05:43:00+00:00", "rows": ROWS}, cfg)
    assert sec["ranked_at"] == "2026-12-08T05:43:00+00:00" and sec["price_rule"] == CFG["price_rule"]
    assert sec["items"] == [{"id": 5, "name": "No Buy Order", "notes": 3, "price": 12},
                            {"id": 2, "name": "Exotic Mantle", "notes": 75, "price": 400}]


def test_schema_describes_the_section():
    schema = json.loads((ROOT / "schema/pack.schema.json").read_text(encoding="utf-8"))
    prop = schema["properties"]["research_note_gear"]
    item = prop["properties"]["items"]["items"]
    for snap in ({"fetched_at": "x", "rows": ROWS}, {"fetched_at": "x", "rows": ROWS, "listings": {"5": [[12, 40]]}}):
        sec = rng.section(snap, CFG)
        assert set(prop["required"]) <= set(sec) and set(sec) <= set(prop["properties"])
        assert set(item["required"]) <= set(sec["items"][0]) <= set(item["properties"])
    lv = item["properties"]["listings"]["items"]
    assert lv["minItems"] == lv["maxItems"] == 2 and lv["items"]["minimum"] == 1


# ---- fetching from the API (fake replies) ---------------------------------------------------------------

def item(i, name, typ, dtype, rarity, level, flags=()):
    return {"id": i, "name": name, "type": typ, "details": {"type": dtype}, "rarity": rarity, "level": level,
            "flags": list(flags)}


API = {
    "/v2/recipes": [11, 12, 13, 14, 15, 16, 17],
    "/v2/recipes?ids=11,12,13,14,15,16,17": [
        {"id": 11, "type": "Coat", "output_item_id": 101},
        {"id": 12, "type": "Sword", "output_item_id": 102},
        {"id": 13, "type": "Amulet", "output_item_id": 103},
        {"id": 14, "type": "Coat", "output_item_id": 104},
        {"id": 15, "type": "Coat", "output_item_id": 105},
        {"id": 16, "type": "Boots", "output_item_id": 106},
        {"id": 17, "type": "Refinement", "output_item_id": 107},
    ],
    "/v2/items?ids=101,102,104,105,106": [
        item(101, "Exotic Coat", "Armor", "Coat", "Exotic", 80, ["SoulBindOnUse"]),
        item(102, "Exotic Sword", "Weapon", "Sword", "Exotic", 80),
        item(104, "Ascended Coat", "Armor", "Coat", "Ascended", 80, ["AccountBound"]),
        item(105, "Bound Exotic Coat", "Armor", "Coat", "Exotic", 80, ["AccountBound"]),
        item(106, "Fine Boots", "Armor", "Boots", "Fine", 30),
    ],
    "/v2/commerce/prices?ids=101,102,106": [
        {"id": 101, "buys": {"unit_price": 300, "quantity": 9}, "sells": {"unit_price": 450, "quantity": 30}},
        {"id": 106, "buys": {"unit_price": 0, "quantity": 0}, "sells": {"unit_price": 15, "quantity": 12}},
    ],   # 102 not on the Trading Post
    "/v2/commerce/listings?ids=101,106": [
        {"id": 101, "buys": [{"listings": 1, "unit_price": 300, "quantity": 9}],
         "sells": [{"listings": 2, "unit_price": 450, "quantity": 20}, {"listings": 1, "unit_price": 451, "quantity": 10},
                   {"listings": 1, "unit_price": 1350, "quantity": 5}, {"listings": 1, "unit_price": 1351, "quantity": 50}]},
        {"id": 106, "buys": [], "sells": [{"listings": 3, "unit_price": 15, "quantity": 12}]},
    ],
}


def fake_get(path):
    if path.startswith("/v2/commerce/listings?ids="):   # any subset of the listed items
        ids = {int(i) for i in path.split("=", 1)[1].split(",")}
        return [copy.deepcopy(r) for r in API["/v2/commerce/listings?ids=101,106"] if r["id"] in ids] or None
    return copy.deepcopy(API[path])


def test_fetch_keeps_tradeable_researchable_gear_with_prices():
    snap = rng.fetch(fake_get, CFG, "2026-12-08T05:43:00+00:00", log=lambda *_: None)
    assert snap["counts"] == {"recipes": 7, "gear_outputs": 5, "candidates": 3, "priced": 2, "eligible": 2, "kept": 2,
                              "listed": 2}
    assert snap["rows"] == [[101, "Exotic Coat", "Exotic", 80, "Armor", 300, 450, 30],
                            [106, "Fine Boots", "Fine", 30, "Armor", 0, 15, 12]]
    # listing depth up to 3 x the ranked price (450 -> 1350): the 1351 level is past it
    assert CFG["listings"]["price_ceiling"] == 3.0
    assert snap["listings"] == {"101": [[450, 20], [451, 10], [1350, 5]], "106": [[15, 12]]}
    sec = rng.section(snap, CFG)
    assert [r["id"] for r in sec["items"]] == [106, 101]   # 5.0 then 6.0 a note
    assert [r["listings"] for r in sec["items"]] == [[[15, 12]], [[450, 20], [451, 10], [1350, 5]]]
    assert sec["listings_rule"] == CFG["listings"]["rule"]


def test_fetch_reads_listings_only_for_the_listed_items():
    seen = []

    def get(path):
        seen.append(path)
        return fake_get(path)
    rng.fetch(get, dict(CFG, top=1), "t", log=lambda *_: None)
    assert [p for p in seen if "listings" in p] == ["/v2/commerce/listings?ids=106"] or \
        pytest.fail(f"listings asked for {seen}")


def test_fetch_item_with_no_listings_left_gets_an_empty_depth():
    api = dict(API)
    api["/v2/commerce/listings?ids=101,106"] = [API["/v2/commerce/listings?ids=101,106"][0]]   # 106 sold out
    snap = rng.fetch(lambda p: copy.deepcopy(api[p]), CFG, "t", log=lambda *_: None)
    assert snap["listings"]["106"] == [] and snap["counts"]["listed"] == 1
    assert rng.section(snap, CFG)["items"][0]["listings"] == []


# ---- listing depth -------------------------------------------------------------------------------------

def test_depth_up_to_the_price_ceiling_cheapest_first():
    cfg = dict(CFG, listings=dict(CFG["listings"], price_ceiling=1.5, max_levels=200))
    levels = [[160, 5], [100, 30], [150, 7], [151, 9], [101, 0], [0, 4]]
    assert rng.depth(levels, 100, cfg) == [[100, 30], [150, 7]]   # sorted; no units / no price dropped; 151 > 150


def test_depth_keeps_the_lowest_level_above_the_ceiling():
    # the cheap listings were bought between the prices and the listings call
    assert rng.depth([[500, 3], [501, 8]], 100, CFG) == [[500, 3]]
    assert rng.depth([], 100, CFG) == []


def test_depth_at_most_max_levels():
    cfg = dict(CFG, listings=dict(CFG["listings"], max_levels=3))
    assert rng.depth([[100 + i, 1] for i in range(10)], 100, cfg) == [[100, 1], [101, 1], [102, 1]]


def test_units_within():
    assert rng.units_within([[100, 30], [150, 7], [151, 9]], 100, 1.5) == 37
    assert rng.units_within([[100, 30], [150, 7]], 100, 1.0) == 30


def test_section_from_a_snapshot_with_listings():
    snap = {"fetched_at": "t", "rows": ROWS, "listings": {"5": [[12, 40], [13, 2], [37, 9]], "2": []}}   # 37 > 3 x 12
    sec = rng.section(snap, dict(CFG, top=2))
    assert list(sec) == ["ranked_at", "price_rule", "listings_rule", "items"]
    assert sec["items"][0] == {"id": 5, "name": "No Buy Order", "notes": 3, "price": 12, "listings": [[12, 40], [13, 2]]}
    assert sec["items"][1]["listings"] == []   # nothing listed when read


def test_section_from_an_old_snapshot_has_no_listing_fields():
    sec = rng.section({"fetched_at": "t", "rows": ROWS}, CFG)
    assert "listings_rule" not in sec and all("listings" not in r for r in sec["items"])


def test_fetch_keeps_only_the_cheapest_keep_prices():
    snap = rng.fetch(fake_get, dict(CFG, keep_prices=1, top=1), "t", log=lambda *_: None)
    assert [r[0] for r in snap["rows"]] == [106] and snap["counts"]["eligible"] == 2
    # never fewer than the listed items, or an offline build would rank a different top list
    snap = rng.fetch(fake_get, dict(CFG, keep_prices=1, top=2), "t", log=lambda *_: None)
    assert [r[0] for r in snap["rows"]] == [101, 106] and set(snap["listings"]) == {"101", "106"}


def test_snapshot_text_round_trips_and_ranks_the_same(tmp_path):
    snap = rng.fetch(fake_get, CFG, "2026-12-08T05:43:00+00:00", log=lambda *_: None)
    assert snap["listings"]
    rng.save(tmp_path, snap)
    assert rng.load(tmp_path) == snap
    old = {k: v for k, v in snap.items() if k != "listings"}   # a snapshot from before D11 still round-trips
    assert json.loads(rng.dumps(old)) == old
    assert rng.section(rng.load(tmp_path), CFG) == rng.section(snap, CFG)
    assert (tmp_path / rng.SNAPSHOT_NAME).read_text(encoding="utf-8") == rng.dumps(snap)


def test_pack_section_online_offline_and_api_down(tmp_path):
    sec, warn, stale = rng.pack_section(tmp_path, offline=True, cfg=CFG)
    assert sec is None and not stale and "left out" in warn[0]
    live, warn, stale = rng.pack_section(tmp_path, offline=False, cfg=CFG, get=fake_get, log=lambda *_: None)
    assert live["items"] and not stale
    assert rng.pack_section(tmp_path, offline=True, cfg=CFG)[0] == live          # offline parity

    def down(path):
        raise OSError("API down")
    sec, warn, stale = rng.pack_section(tmp_path, offline=False, cfg=CFG, get=down, log=lambda *_: None)
    assert stale and sec == live and warn[0].startswith("STALE: Research Note gear")


def test_patch_replaces_only_the_list(tmp_path):
    pack = {"format_version": 1, "generated_at": "g", "nodes": [{"id": "x"}], "research_note_gear": {"items": []}}
    sec = rng.section({"fetched_at": "t", "rows": ROWS}, CFG)
    out = rng.patch(pack, sec)
    assert out["research_note_gear"] == sec and {k: v for k, v in out.items() if k != "research_note_gear"} == \
        {k: v for k, v in pack.items() if k != "research_note_gear"}
    rng.write_pack(out, tmp_path)
    body = (tmp_path / "pack.json").read_text(encoding="utf-8")
    import hashlib
    assert (tmp_path / "pack.json.sha256").read_text().split()[0] == hashlib.sha256(body.encode()).hexdigest()


def gear_only_check(prev: dict, new: dict) -> None:
    """build-pack.yml "Refresh Research Note gear": only the gear list may differ, and it has 20 items."""
    rest = lambda p: {k: v for k, v in p.items() if k != "research_note_gear"}   # noqa: E731
    assert rest(prev) == rest(new), "the refreshed pack differs outside research_note_gear"
    assert len(new["research_note_gear"]["items"]) >= 20, "fewer than 20 Research Note gear items ranked"


def test_gear_only_refresh_with_listings_changes_only_the_list(tmp_path):
    """The daily gear_only path (refresh, then patch onto latest) on a pack whose list has no listings yet."""
    rows = [[1000 + i, f"Gear {i}", "Fine", 40, "Armor", 1, 100 + i, 50] for i in range(25)]
    old = rng.section({"fetched_at": "t0", "rows": rows}, CFG)
    prev = {"format_version": 1, "generated_at": "g", "nodes": [{"id": "x"}], "research_note_gear": old}
    snap = {"about": "a", "fetched_at": "t1", "counts": {}, "rows": rows,
            "listings": {str(r[0]): [[r[6], 40], [r[6] + 1, 300]] for r in rows[:CFG["top"]]}}
    rng.save(tmp_path / "snap", snap)
    assert rng.main(["--snapshot", str(tmp_path / "snap"), "patch", "--pack", str(_write(tmp_path, prev)),
                     "--out", str(tmp_path / "dist")]) == 0
    new = json.loads((tmp_path / "dist" / "pack.json").read_text(encoding="utf-8"))
    gear_only_check(prev, new)
    assert all(r["listings"] for r in new["research_note_gear"]["items"]) and "listings" not in old["items"][0]


def _write(tmp_path, pack):
    f = tmp_path / "prev.json"
    f.write_text(json.dumps(pack), encoding="utf-8")
    return f


class _Reply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_api_client_retries_and_reads_404_as_no_ids():
    calls, sleeps = [], []

    def opener(req, timeout):
        calls.append(req.full_url)
        if len(calls) == 1:
            raise urllib.error.HTTPError(req.full_url, 503, "busy", {}, None)
        if "prices" in req.full_url:
            raise urllib.error.HTTPError(req.full_url, 404, "all ids provided are invalid", {}, None)
        return _Reply(b"[1, 2]")

    api = rng.Api(base="https://api.test", sleep=sleeps.append, opener=opener)
    assert api.get("/v2/recipes") == [1, 2] and len(calls) == 2 and rng.RETRY_PAUSE_S in sleeps
    assert api.get("/v2/commerce/prices?ids=9") is None


# ---- the committed snapshot (written by the build on GitHub Actions) ---------------------------------------

def test_committed_snapshot_ranks_a_full_list():
    snap = rng.load(ROOT / "snapshot")
    if snap is None:
        pytest.skip("no snapshot/research-note-gear.json yet (the first build on GitHub Actions writes it)")
    sec = rng.section(snap, CFG)
    assert len(sec["items"]) == CFG["top"]
    costs = [r["price"] / r["notes"] for r in sec["items"]]
    assert costs == sorted(costs) and all(r["price"] >= 1 and r["notes"] > 0 for r in sec["items"])
    assert len({r["id"] for r in sec["items"]}) == CFG["top"]
    if "listings" in snap:   # written by the build on GitHub Actions since D11
        for r in sec["items"]:
            lv = r["listings"]
            assert lv == sorted(lv) and all(p >= 1 and q >= 1 for p, q in lv)
            assert all(p <= r["price"] * CFG["listings"]["price_ceiling"] for p, _ in lv[1:])
