# D11: Research Note gear listing depth (day work, Data, 2026-12-12)

Night queue item D11, taken as day work (addon `docs/NIGHT_QUEUE.md`). Each of the 20 items in the pack's
`research_note_gear` now carries its Trading Post sell listings, so Planner (night N22) can cap each item's buys by
the units really listed and spill to the next item, instead of buying 10,500 Strong Acolyte Gloves at 1s 84c.

## Layout

Pack, `research_note_gear` (schema `schema/pack.schema.json`):

```json
{
  "ranked_at": "2026-12-12T10:56:11+00:00",
  "price_rule": "lowest listing (buy now) when ranked; ...",
  "listings_rule": "sell listings [unit price, quantity] cheapest first, up to 3 times the price ranked on (always the lowest level), read when ranked; the addon prices the items live",
  "items": [
    {"id": 10988, "name": "Strong Acolyte Gloves", "notes": 5, "price": 184,
     "listings": [[184, 1], [185, 13], [186, 1], [187, 18], [188, 41], ...]}
  ]
}
```

- `listings`: `[unit price in copper, units listed at that price]` from `/v2/commerce/listings` (`sells`), read right
  after `/v2/commerce/prices` in the same run, cheapest first. An empty list means nothing was listed when read.
- Depth by price, not by level count: every level up to 3 times the price the item ranked on (`config/research_note_gear.json`
  `listings.price_ceiling`). The lowest level always stays, even above the ceiling (the cheap listings can be bought
  between the two calls). At most 200 levels per item (`listings.max_levels`), a guard on the pack's size.
- The ranking, the 20 items, their notes and prices are unchanged. Nothing else in the pack changes.
- Snapshot: `snapshot/research-note-gear.json` gains `"listings": {"<item id>": [[price, units], ...]}` for the 20
  listed items (one item a line) and `counts.listed`. An offline build gives the same section (offline parity).
  A snapshot from before D11 has no `listings`; its section then has no `listings` and no `listings_rule`.
- The daily 05:43 UTC `gear_only` refresh fetches the depth with the prices (one more API call, 138 in all) and
  patches it into `latest`; its "only the gear list changed" check passes (branch run 48964801190, and a local
  test of the same check, `test_gear_only_refresh_with_listings_changes_only_the_list`).

Why 3 times: the first live read (branch run 48964801190, 10:45 UTC, depth 2 times) found thin markets: 1 to 42
units at the ranked price and 2,508 items in all within 2 times. At 3 times the cheapest item costs about 110 copper a
note, twice the 20th item's ranked price (55 copper), so Planner sees further before the list runs out.

## One day's numbers (snapshot `e8a1cd2`, ranked 2026-12-12 10:56 UTC)

The 5 cheapest items (the queue item's measure: units listed within 1.5 times the ranked price):

| # | Item | Notes | Ranked price | Units at that price | Units within 1.5x | Units within 3x (kept) |
|---|---|---|---|---|---|---|
| 1 | Strong Acolyte Gloves (10988) | 5 | 184c | 1 | 137 | 377 in 40 levels |
| 2 | Vigorous Acolyte Gloves (10991) | 5 | 188c | 1 | 6 | 74 in 23 levels |
| 3 | Rejuvenating Acolyte Gloves (11376) | 5 | 188c | 3 | 14 | 124 in 20 levels |
| 4 | Hearty Acolyte Gloves (10989) | 5 | 189c | 1 | 55 | 143 in 23 levels |
| 5 | Strong Leather Mask (11664) | 5 | 196c | 1 | 243 | 325 in 14 levels |

All 20 items: 1,350 items (6,076 notes) within 1.5 times; 2,508 items within 2 times; 3,804 items (17,076 notes)
within 3 times, in 568 levels. The section is 6,602 bytes.

For Planner (N22): the listed depth does not cover a large plan. 52,500 notes (the 10,500 gloves of N22's report)
taken cheapest per note across all 20 items' levels run out with 35,424 notes still needed (138.5 gold spent on the
17,076 notes that are listed). The cap needs a rule for what a plan does past the listed depth.

## Gate

- Data tests: 212 passed (CI "Test" step and local).
- Offline parity: dry-run build 48965458177 on `main` (`dbefa45`, snapshot commit `e8a1cd2`), "Offline rebuild
  matches" green, listing depth for 20 of 20 items.
- `gear_only` path: branch run 48964801190 (refresh, patch onto `latest`, "only the gear list changed" check) green.
- Regression `--pack data:5a1be9e` (the code, snapshot without depth): run 48964804426, exit 0, no difference.
- Regression `--pack data:e8a1cd2` (snapshot with depth): run 48966452098, exit 0, no difference (pack_check 0 failed;
  the addon does not read the gear list yet).
- The gated offline pack equals `latest` (`pack-20261212-0901`) except `generated_at`, `stale_sources` (offline) and
  the gear list.

## Published

`gear_only` publish on `main` (run 48966856946, 11:08 UTC; snapshot commit `1fdef79`): `latest` keeps
`pack-20261212-0901`'s gated content and gets the gear list with listing depth, as the daily refresh does. Served
`pack.json` 2,719,918 B (sha256 5ce9627f6042...): equal to the offline build of `1fdef79` except `generated_at` and
`stale_sources` (offline), so the served list is the snapshot's. Its 20 items differ from the 10:56 list (Trading
Post prices moved in 12 minutes; the 05:43 refresh changes them every day the same way).
