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
