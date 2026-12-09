# Night 2026-12-09  (status: open)
Runs: data https://claude.ai/code/session_01T6dtVoAYrSPxRJHeKQacfn 01:29 London-

Start of the night: the 2026-12-08 report says "Promoted", so data `night` (was d9dac3e) was reset to data `main` (6c8dabd) and the lock put back on top. Data `main` holds only the 2026-12-07 report, so the 2026-12-08 section was carried over from the old `night` (20e87d6) below this one (decision R0.1). The open data items tonight: D4. D5 was done by the day Data chat (status "done 2026-12-09 00:3x"), so this run does not take it.

## Rule changes
- None.

## Items

## For the owner

# Night 2026-12-08  (status: Promoted 2026-12-08: D3 promoted to data `main` (`ab15f28`) with its decisions; D2 held for day work with addon N5 (owner 10:11), branch `night-2026-12-08-D2` kept)
Runs: data https://claude.ai/code/session_01T6dtVnZKJ5T861AjNy25nH 23:57 (7 December)-00:45 London (queue done: D2 and D3 were the open data items; N4b waits for Lead)

Start of the night: the 2026-12-07 report says "Promoted", so data `night` was reset to data `main` (8722a83) and the lock put back on top. The night is named after the morning it ends on (2026-12-08), as last night's was; the run started at 23:57 on 7 December, three minutes before the night cap.

## Rule changes
- None.

## Items

### D2 Raid wings and challenge-mode rows into the night pack: done
- Branch `night-2026-12-08-D2` (data repo): merge of `raid-wings` f90b044; merged into `night` as 6651c76. The night-pack publish committed its snapshot to `night` as eba4bcf.
- Gate: data tests 143 passed. Offline build: 206 legendaries, 1,916 nodes, 825 activities (was 819), warnings unchanged (148 lines). Addon regression on addon `main` 7b13c03 with `--pack data:f90b044`: run 47949577791, exit 0, all_v2 0 failed, sets_v2 0 failed, native tests passed. Full new baselines from accept run 47950275251 (same commit and pack), used only to explain the moves below and not committed: the data lane does not edit the addon repo; N5 accepts its own baselines against this pack.
- Night pack: published as `night-pack`, run 47954310309 (success; "Offline rebuild matches" green; `Publish` to `latest` skipped). This was the first second publish of `night-pack`: the same release (id 471699055) is still a pre-release, not a draft, not latest, 12 files; its `pack.json` was replaced (2,481,718 B, sha256 d404284697d1...), and the file served at `releases/download/night-pack/pack.json` has that sha256 and matches `pack.json.sha256`. The published pack equals the offline build of 6651c76 except `generated_at` and `stale_sources`. `latest` untouched: release 472190245, all 11 files with the same ids and sizes before and after; it is still the repo's Latest.

What the pack now has (category in brackets):

| Row | Category | Time | Magnetite Shards | Legendary Insight | Week limit |
|---|---|---|---|---|---|
| Spirit Vale | Raids | 45 min | 38 | 4 | 1 |
| Salvation Pass | Raids | 45 min | 42 | 3 | 1 |
| Stronghold of the Faithful | Raids | 45 min | 34 | 4 | 1, shared with its CM row |
| Bastion of the Penitent | Raids | 45 min | 52 | 4 | 1, shared with its CM row |
| Hall of Chains | Raids | 45 min | 58 | 4 | 1, shared with its CM row |
| Mythwright Gambit | Raids | 45 min | 50 | 3 | 1, shared with its CM row |
| The Key of Ahdashim | Raids | 45 min | 46 | 3 | 1, shared with its CM row |
| Mount Balrior | Raids | 45 min | 55 | 3 | 1, shared with its CM row |
| Stronghold of the Faithful (challenge mode) | CM Raids | 67.5 min | 44 | 4 | shared |
| Bastion of the Penitent (challenge mode) | CM Raids | 67.5 min | 92 | 4 | shared |
| Hall of Chains (challenge mode) | CM Raids | 67.5 min | 78 | 4 | shared |
| Mythwright Gambit (challenge mode) | CM Raids | 67.5 min | 80 | 3 | shared |
| The Key of Ahdashim (challenge mode) | CM Raids | 67.5 min | 76 | 3 | shared |
| Mount Balrior (challenge mode) | CM Raids | 67.5 min | 85 | 3 | shared |
| Daily raid bounties (4 encounters) | Raids | 45 min | (bounty yields) | | once a day |

Category counts: Raids 10 (the 8 wings, the daily raid bounties and Forsaken Thicket, an older place row with no time or yields), CM Raids 6; every other category unchanged. Pack nodes: only Magnetite Shard (13 new activity sources) and Legendary Insight (6 new, the CM rows) changed.

Plan moves (all small; largest first). The cause of all of them is the same: raid wings now have a time and their shard and Insight yields, and the CM rows are new, so plans that need Magnetite Shards or Legendary Insight can clear whole wings once a week.
1. Aurora (all legendaries list), Balanced and Fastest: 34 -> 33 days, 135 -> 129 h, gold unchanged. A single-goal run (pack-check run 47954109775) shows the plan clearing Bastion of the Penitent (CM), Mount Balrior (CM) and Hall of Chains once a week for 5 weeks: 1,175 shards and 55 Insight for 15 h. Aurora Cheapest: 85 -> 84 days, 337 -> 334 h, +1g.
2. Six Cheapest plans finish one day later (Flames of War +4 h -4g; The Shining Blade and Claw of the Khan-Ur +2 h -4g; Eureka +2 h; Pharus +1 h; Meteorlogicus +0 h -1g): the cheaper raid shards change which weekly sources fill the last week, and whole runs a day round to one more day.
3. Perfected Envoy (Heavy) full set, Balanced and Fastest: 80 -> 79 h, +22g; (Light): 79 -> 80 h, -8g; (Medium) small. Envoy armor needs Legendary Insight, which the wings now give with a time.
4. Everything else: 87 of 196 legendary lines and 3 of 15 set lines changed, almost all Fastest gold by a few gold (overall +92g summed over 103 strategy moves, -6 h summed); 3 plans one day sooner, 6 one day later.
5. Schedule slips: legendaries still 26 of 618 plans end after their finish day (HOPE Cheapest no longer slips, Aurene's Claw Cheapest now ends 7 days after its finish, the worst is 7 days, was 6); sets 0 -> 4 of 63 (Envoy Heavy and Light, Balanced and Fastest, by 1 day). Aurora single-goal: Fastest's schedule now takes 7 days for a +7 finish (was 6).
6. Aurora gate test (aurora_v2): Balanced 24.1 -> 24.2 h, Fastest 24.2 -> 24.3 h, Trading Post +0.17g; salvage counts move by a few pieces.

Known gap until N5: the addon's per-boss raid records are still in the overlay, so these plans can clear a wing and also one of its bosses in the same week. The Aurora Balanced plan above runs Bastion of the Penitent (CM) and Deimos, Hall of Chains and Dhuum, Mount Balrior (CM) and Ura, 5 times each: that boss's weekly loot is counted twice. Part of the gains in moves 1 and 3 may disappear when N5 folds the per-boss records. Only the night DLL reads this pack.

Decision log:
- D2.1 What to call tonight's night (branch names and report section)?
  - Options: a) 2026-12-08, the morning it ends on; b) 2026-12-07, the evening it started on.
  - Pick: a, because last night's report and branches were named after the morning date (its run was at 02:30 on 7 December), and b would clash with the 2026-12-07 section and the addon's `night-2026-12-07-*` branches. Confidence high.
  - Impact: branch `night-2026-12-08-D2`, this section's title.
  - Undo: rename only; no data effect.
- D2.2 Merge conflict in `lookup/index.json` (the queue expected a clean merge).
  - Options: a) keep every cache entry of both sides (union; on a shared key the newer fetch); b) keep `night`'s index and re-index; c) keep `raid-wings`' index.
  - Pick: a, because both sides only added entries next to each other in the sorted index (5 wing pages and 1 raid-bounty template call from `raid-wings`, the trader pages from `main`); the result is written in `tools/lookup.py`'s own format and all 340 entries point at files that exist. Confidence high.
  - Impact: none on the pack (the lookup cache is not read by the build).
  - Undo: commit f90b044 (the merge).
- D2.3 Merge although plans move and the per-boss raid records can double count.
  - Options: a) merge and publish the night pack, report the moves and the gap; b) hold D2 until N5 folds the per-boss records.
  - Pick: a, because the queue says N5 gates against this pack (N5 cannot start without it), only the night DLL reads `night-pack`, regression exit 0 with 0 failed, and every move traces to the raid rows. Confidence medium (the double count makes some moves look better than they will be).
  - Impact: night pack has the raid wings; N5 can start.
  - Undo: revert merge 6651c76 on `night` and republish the night pack.

### D3 Random-availability list, wiki research: done
- Branch `night-2026-12-08-D3` (data repo): wiki answers in the lookup cache (probe runs 47955073795 and 47955229653, commits 0aed20d, a5ec647), the table in `docs/research/random_availability.md` (24403b5); merged into `night` as 4f2fd79.
- Gate: data tests 143 passed; offline build identical to the published night pack (only `generated_at` and `stale_sources` differ). Only docs and the lookup cache changed, so no plan can move and no addon regression was run.
- Night pack: republished as `night-pack`, run 47956089183 (success, `latest` skipped). Content unchanged apart from `generated_at`; served sha256 d35fad8751a7... matches `pack.json.sha256`; release 471699055 still a pre-release with 12 files; `latest` untouched (same asset ids and sizes).
- Result: 179 entries checked (78 flagged, 101 buyable on demand; the 11 Trading Post Research Note rows are not vendor offers and were left out): 126 confirmed, 52 changed, 1 assumed. One line per entry, with the rule the wiki states and the page revision, in `docs/research/random_availability.md`. What changed:
  1. 42 flagged rows name the wrong kind of crafting bag. Gharr Leadclaw's five daily tabs and the Karmic Converter offer Karmic Crafting Bags (Tiny to Heavy), the list says plain Crafting Bags; the Fractal Reliquary offers plain Crafting Bags, the list says Karmic. (Template:Inventory/Gharr Leadclaw 1 2981358, /4 3013556, /5 3013557; Template:Inventory/Karmic Converter 3220936; Template:Inventory/Fractal Reliquary 2984086.)
  2. Pile of Elonian Trade Contracts for 35 Fine, Masterwork or Rare Rift Essence gives 10 per exchange, the list has 1 (3 rows; Template:Inventory/Gharr Leadclaw 2 2981849).
  3. Astral Fluctuating Mass: "Limited to 42 total purchases per week" across the 30 Weekly Sales offers, not 42 per offer (4 rows; same page).
  4. Three "always stocked" rows are festival-only: Festive Bag of Materials (Wintersday; Charity Corps Seraph (Wintersday Crafting) 3074451), Chest of Legendary Shards and Tyrian Exchange Voucher for Festival Tokens (Festival of the Four Winds; Festival Rewards Vendor (Weekly) 3181899).
  5. Every flagged tab's rule is confirmed as chance availability: one purchase a day; three random offers (Gharr tabs, plus two or three fixed offers; Karmic Converter three of 25, shared with the Wizard's Gobbler and fully random since the 10 November 2026 update); Fractal Reliquary four a day with the Fractal Encryption Key always first.
- Decision log:
  - D3.1 How to check 179 rows without scraping.
    - Options: a) the vendor tab's inventory template (rows and the tab's own rule text) plus one SMW ask per vendor with its purchase caps, all through the lookup cache; b) one SMW ask per item.
    - Pick: a, because the "random" rule is written only in the tab's text, and two probe jobs (72 requests at the cache's 1 s / 2 s pace) covered every vendor; item asks cached on 2026-12-07 were used to find the vendors. Confidence high.
    - Impact: none on the pack.
    - Undo: commits 0aed20d and a5ec647 (cache answers only).
  - D3.2 Heavy Crafting Bag for 300 Festival Tokens, which the wiki cannot settle.
    - Options: a) "assumed: festival-only" with the reason; b) "confirmed".
    - Pick: a, because the vendor matched (Festival Rewards Vendor (Festival Rewards) 3182887) is only there during the Festival of the Four Winds, while the item's vendor list also names the Four Winds Vendor in Hooligan's Route at the same price, whose page was not fetched. Confidence low; "assumed".
    - Impact: N4b decides whether to gate that row.
    - Undo: one line in `docs/research/random_availability.md` (24403b5).
  - D3.3 Mark the Karmic / plain bag rows "changed" although the overlay's ids may already be right.
    - Options: a) "changed", with a note that the overlay's Heavy-bag ids already say Karmic on the Gharr and Karmic Converter tabs; b) "confirmed" where the overlay id matches.
    - Pick: a, because the list itself names the plain bag, and N4b applies the list; the note tells N4b where only the name is off. On the Fractal Reliquary the overlay id is Karmic, which the wiki does not support. Confidence medium.
    - Impact: 42 rows for N4b to look at; outputs of Karmic and plain bags may differ.
    - Undo: same file, commit 24403b5.
  - D3.4 Republish the night pack though D3 does not change it.
    - Options: a) publish, as step 8 of the night procedure says for every done data item; b) skip, since the pack is the same.
    - Pick: a, to follow the procedure as written; the build reused the snapshot (no new snapshot commit) and the content is identical apart from the build time. Confidence high.
    - Impact: none.
    - Undo: nothing to undo.

## For the owner
- D2's night pack makes plans clear a raid wing and also one of its bosses (from the per-boss records) in the same week, counting that boss's weekly loot twice, until N5 folds those records. Only the night DLL is affected.
- D3 for N4b (addon lane, waits for Lead to copy the table): the Karmic / plain crafting-bag names on 42 rows (and the Fractal Reliquary rows whose overlay id says Karmic), Pile of Elonian Trade Contracts 10 per exchange, the shared 42-a-week Astral Fluctuating Mass limit, and three festival-only vendor rows. The table is `docs/research/random_availability.md` on data `night`.
- The regression for D2 started at 23:59, a minute before the night cap, so it used the full runner (18 processes); every later job tonight ran under the cap.
- `raid-wings` did not merge cleanly into `night` as the queue said: `lookup/index.json` conflicted (both sides added cache entries). Resolved as decision D2.2.

# Night 2026-12-07  (status: Promoted 2026-12-07)

Promoted by Lead with the owner at 07:00 London: data `night` (the night-pack publish choice in `build-pack.yml`, which the owner reviewed and accepted, and the 2026-12-07 snapshot) fast-forwarded into data `main`. D1 stays on `raid-wings` as planned; the owner accepted its decisions D1.1 to D1.8, and it ships with the Planner rule that never plans a single raid boss.
Runs: data https://claude.ai/code/session_01T6dtVm7rKoxQwKwe5MQwjj 02:30-02:35 London (queue done: D1 was the only data item)

Start of the night: no earlier data report existed and data `night` was not equal to data `main`, so `night` was not reset; `origin/main` (6ab7b0b) was already contained in `night` (nothing to merge). The run waited from 01:58 until the setup marker appeared on the addon `night` branch at 02:30.

## Rule changes
- None yet.

## Items

### D1 Raid challenge-mode rows: done
- Branch `raid-wings` (data repo), commits 7e2feeb (the rows), 829eb2f (shared weekly cap), 4c3e08b (schema notes); research fetch committed as 46b77a2 (probe run 47736108606, five wing pages). As the queue says, `raid-wings` is not merged into `night` and nothing was published; it merges cleanly into both `main` and `night` (checked with `git merge-tree`).
- Gate: data tests 141 passed (3 new). Offline build of `raid-wings` before and after: the only differences are the six new rows, a `group` and a weekly cap group on the six normal wings they belong to, and the six new rows as sources of Magnetite Shard and Legendary Insight. Build warnings unchanged. Category counts: CM Raids 6 (was 0), everything else unchanged. No addon regression run (decision D1.8).
- Plan moves: none on `night` (nothing merged). On `raid-wings`, a CM row is only chosen over its normal wing when 10 extra Magnetite Shards per challenge-mode boss are worth 22.5 extra minutes to the plan.

Research (wiki through the lookup cache; nothing guessed):

| Fact | Value | Wiki page, revid |
|---|---|---|
| Raid bosses with a challenge mode | Wing 3: Keep Construct. Wing 4: Cairn, Mursaat Overseer, Samarog, Deimos. Wing 5: Soulless Horror, Dhuum. Wing 6: Conjured Amalgamate, Twin Largos, Qadim. Wing 7: Cardinal Sabir, Cardinal Adina, Qadim the Peerless. Wing 8: Greer, Decima, Ura. Wings 1 and 2: none. 16 bosses. | Challenge Mote (redirect from Challenge Mode), 3170385; the same 16 carry the "+10 for challenge mode" mark on Magnetite Shard, 3175208 |
| What a challenge-mode kill adds, once per boss per week, on top of the normal rewards | 2 gold, 10 Magnetite Shards, 133,350 experience, one random exotic weapon or armor piece. End of Dragons and later encounters also give an Antique Summoning Stone and their Magnificent Coffer (none of them is in a wing). | Raid, 3221368, "Rewards", "Challenge mode" |
| Challenge-mode shards and the weekly cap | Challenge-mode shards do not count toward the 800 a week cap | Magnetite Shard, 3175208 |
| Extra shards per wing with every challenge mode on | Wing 3 +10, wing 4 +40, wing 5 +20, wing 6 +30, wing 7 +30, wing 8 +30 (matches 10 per boss) | Magnetite Shard, 3175208, "Totals per raid", "+ All CMs" |
| Legendary Insight from challenge modes | None extra (removed with the raid changes of 3 February 2026) | Legendary Insight, 3217600 |
| Other challenge-mode rewards on the wing pages | None; the pages describe only the harder mechanics | Stronghold of the Faithful 3222487, Bastion of the Penitent 3222488, Hall of Chains 3222489, Mythwright Gambit 3222490, The Key of Ahdashim 3222491, Mount Balrior 3222492 |

The six new rows (normal wing first):

| Row | Time | Magnetite Shards | Legendary Insight | Gold in the description |
|---|---|---|---|---|
| Stronghold of the Faithful (challenge mode) | 45 -> 67.5 min | 34 -> 44 | 4 | 2 |
| Bastion of the Penitent (challenge mode) | 45 -> 67.5 min | 52 -> 92 | 4 | 8 |
| Hall of Chains (challenge mode) | 45 -> 67.5 min | 58 -> 78 | 4 | 4 |
| Mythwright Gambit (challenge mode) | 45 -> 67.5 min | 50 -> 80 | 3 | 6 |
| The Key of Ahdashim (challenge mode) | 45 -> 67.5 min | 46 -> 76 | 3 | 6 |
| Mount Balrior (challenge mode) | 45 -> 67.5 min | 55 -> 85 | 3 | 6 |

- Decision log:
  - D1.1 Which wings get a challenge-mode row?
    - Options: a) every wing with at least one challenge-mode boss (wings 3 to 8); b) only wings where every boss has one (wings 4 and 6); c) a) without wing 3, which has a single challenge-mode boss.
    - Pick: a, because it is Lead's default in SPEC 6.7 ("a CM variant exists only for a wing whose bosses have a challenge mode") and the planner can still ignore a weak row; the bosses without a challenge mode (Xera, the events) are simply run normally inside the CM row. Confidence high.
    - Impact: six rows in CM Raids. Wing 3's row is weak (10 shards for 22.5 more minutes), so plans will rarely pick it.
    - Undo: commit 7e2feeb (all CM rows). To drop only wing 3: remove `"cm": true` from Keep Construct and the `"3"` entry of `cm.magnetite_totals` in `config/raid_wings.json`.
  - D1.2 Which challenge-mode rewards become plan yields?
    - Options: a) only the Magnetite Shards as yields; gold, experience and the exotic named in the description; b) also 2 gold per challenge-mode boss as a Coin yield; c) shards only, nothing else mentioned.
    - Pick: a, because the normal wing row carries none of its own gold or exotic either (that loot sits on the per-boss [fast] records), so adding gold only to the CM row would tilt the comparison between the two rows; shards are a pack node and come straight from the wiki. Confidence medium.
    - Impact: CM rows are valued on shards only; their extra gold is visible to the player in the text, not in the plan's gold.
    - Undo: commit 7e2feeb (the description and yields are built in `_apply_cm` in `tools/raid_wings.py`).
  - D1.3 Time of a challenge-mode row for a wing with only some challenge-mode bosses.
    - Options: a) 45 min plus 50% for every CM row, as SPEC 6.7 says; b) scale the 50% by the share of challenge-mode bosses (wing 3 would be about 51 min).
    - Pick: a, because the owner set +50% as the cost of failing and grouping, not of the boss count, and DRF replaces the time once CM runs are recorded. Confidence medium.
    - Impact: all six rows are 67.5 min.
    - Undo: `cm.minutes_factor` in `config/raid_wings.json` (commit 7e2feeb).
  - D1.4 How the plan is kept to one clear a week of either row.
    - Options: a) the shared `group` only, as SPEC 6.7 describes; b) the shared `group` plus a shared weekly cap group `raid-wing-<wing>` (max 1 a week) on both rows.
    - Pick: b, because engine v2 reads `group` as "at most one a play day" (src/plan/v2/Engine.cpp), so with a) a plan could clear the normal wing on Monday and the CM wing on Tuesday and count the weekly loot twice. Confidence high.
    - Impact: the six normal wings gain a cap group (no effect alone, each is once a week already).
    - Undo: commit 829eb2f.
  - D1.5 How a CM row gets the category CM Raids.
    - Options: a) `tools/activity_categories.py` looks an id with a `cm` segment up by its base wing (`loc:hall_of_chains:cm` -> `loc:hall_of_chains` -> Raids -> CM Raids); b) list the six ids in `config/activity_categories.json` `ids`.
    - Pick: a, because it follows the existing rule ("an id with a cm segment takes the CM category of its base") and needs no list to keep in step. Confidence high.
    - Impact: only the six new rows are affected (category counts otherwise unchanged).
    - Undo: commit 7e2feeb (`_base` in `tools/activity_categories.py`).
  - D1.6 Legendary mode (Ura on Mount Balrior) is not modelled.
    - Options: a) leave it out; b) add a legendary-mode row with assumed rewards.
    - Pick: a, because the wiki's Raid rewards list no legendary-mode reward and no number may be guessed. Confidence high.
    - Impact: none.
    - Undo: nothing to undo.
  - D1.7 Schema notes fixed on `raid-wings`.
    - Options: a) fix the pasted-in `bounty_sets` / `bounty_day` / `same_as` inside the encounter properties while adding the `cm` flag; b) only add `cm`.
    - Pick: a, because it is the same block and the schema is documentation only (nothing validates against it, the pack does not change). Confidence high.
    - Impact: none on the pack.
    - Undo: commit 4c3e08b.
  - D1.8 No addon regression gate and no night-pack publish for this item.
    - Options: a) offline build diff and data tests only; b) also `tools/remote.sh regression --pack data:4c3e08b`.
    - Pick: a, because the queue keeps `raid-wings` out of `night` until Planner's single-boss rule ships with it; a regression on that branch would mostly show the earlier wing and bounty rows (not this item) moving plans without that rule, and nothing on `night` changed, so there is nothing to publish. Confidence medium.
    - Impact: the addon gate for the CM rows runs when `raid-wings` ships with the Planner rule.
    - Undo: nothing to undo; run b) any time.
- Night pack: none (nothing merged into `night`).

## For the owner
- D1 is ready on `raid-wings` for Lead to ship with the Planner's single-boss rule. Two choices worth a look: CM rows are valued on Magnetite Shards only, their 2 gold per boss is in the text (D1.2), and the normal wing and its CM row now share a weekly cap so a week has one or the other (D1.4).
- `raid-wings` is behind data `main` (the Convergence CM rows and two snapshots) but merges cleanly.
