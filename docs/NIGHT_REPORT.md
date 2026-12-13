# Night 2026-12-13  (status: Promoted 2026-12-13: D12, D13, D14 and D15 promoted to data `main` with all their decisions (owner 14:0x, one-by-one review); no `latest` publish (plan data equal to `pack-20261213-0006`); owner yes to D12's Fractal Capacitor (Infused) salvage source and to D15's patch-note amounts on all 19 pre-patch event pages of Shipwreck Strand and Starlit Weald, plus the skimmer-page check (queued D16, D17); the quick wiki retry after the 403 followed the owner's 2026-11-12 rule, now also in `CLAUDE.md`)
Runs: data https://claude.ai/code/session_01T6dtVmvw21vWFvVNsUWDts 01:40-02:05 London (D12, D13, D14, D15 done, all four without a pack change; night pack republished; no open data item left; no hand-over)

Start of the night: the 2026-12-12 report says "Promoted" and data `night` was an ancestor of data `main` (`d12759a0`, the publish of `pack-20261213-0006`), so `night` was reset to data `main` with the lock on top (forced push, as the procedure says; nothing was lost: every old `night` commit is in `main`). Data `main` still carries an old lock file from 2026-12-07 (`.night/LOCK-data`, session ...nZKJ5T861AjNy25nH), far older than 3 hours, so it was replaced by this run's lock. Open data items tonight: D12, D13, D14, D15.

Direct game API (trial from tonight): not reachable from this session. `https://api.guildwars2.com` was refused by the session proxy (HTTP 403, "this session's network settings don't allow this host"), so every fact below came through the lookup cache and the probe job on the runners, as before. To use the trial, `api.guildwars2.com` has to be allowed in the session network settings (claude.ai Settings > Capabilities).

Wiki use tonight: two probe jobs (lookup mode) on branch `night-2026-12-13-D12`, both merged into `night`: run 49052703332 (28 requests; 27 fetched, one revisions query of 50 event pages refused by the wiki with HTTP 403 and failed the job) and run 49052848745 (the same 50 pages as ordinary page lookups, success). Answers are in `lookup/` on `night`; nothing went into `snapshot/` or a pack.

## Rule changes
- None.

## Items

### D12 Two open facts: the raid challenge-mode bonus and Fractal Capacitor (Infused) salvage: done (facts only, no row change)
- Branch `night-2026-12-13-D12` (lookup cache answers only), merged into `night` as 5181bf9. No pack change, no gate needed (offline build of the branch equals `pack-20261213-0006` in nodes, legendaries, activities and the gear list; data tests 221 passed). No publish (the item says so).
- **(1) Raid challenge-mode bonus: confirmed, and the six CM wing rows already carry it.**
  - Wiki "Raid" (revid 3221368, 2026-11-26), section "Challenge mode": "In addition to normal mode rewards, once per boss per week: 2 gold, 10 Magnetite Shards, 133,350 experience, one random exotic weapon or armor piece". Wiki "Magnetite Shard" (revid 3175208, 2026-07-29), "Rewarded by": "Awarded for killing bosses with the Challenge mode (CM) activated (10 shards each)", and its encounter table marks the same 16 raid bosses "+10"; the same page says challenge-mode rewards do not count towards the weekly limit of 800 shards from encounters. The Raid page's 2026-02-03 notes: "Challenge modes will continue to reward 10 Magnetite Shards for all encounters". Wiki "Challenge Mote" (revid 3170385) is the boss list the rows were built from.
  - The rows: night D1 / D2 already built the CM wing rows as the normal wing plus 10 Magnetite Shards per challenge-mode boss (`config/raid_wings.json` `cm.per_boss.magnetite` 10). In `latest` (`pack-20261213-0006`): Stronghold of the Faithful 34 to 44 (1 CM boss, +10), Bastion of the Penitent 52 to 92 (4, +40), Hall of Chains 58 to 78 (2, +20), Mythwright Gambit 50 to 80 (3, +30), The Key of Ahdashim 46 to 76 (3, +30), Mount Balrior 55 to 85 (3, +30). Spirit Vale and Salvation Pass have no CM boss and no CM row. The 16 CM bosses in the config are exactly the 16 raid bosses the wiki marks "+10".
  - Proposed row change: none. HANDOFF Data "Gaps" can drop "raid CM bonus (+10 Magnetite a boss a week, to be checked)": checked, and in the rows since D2.
- **(2) Fractal Capacitor (Infused) salvage: yes, 1 Ball of Dark Energy; neither Ad Infinitum's research nor the pack counts it.**
  - Wiki "Fractal Capacitor (Infused)" (revid 3210579, 2026-10-09), "Salvage results": "1 Agony Infusion (5-9)" and "Ball of Dark Energy (1)"; its Notes: "This item can be salvaged for 1 Ball of Dark Energy to use in the collection Legendary Backpack: Ad Infinitum along with the ones obtained from salvaging Upper Bound for a total of 3 needed to purchase the Aetherblade Diploma." Item ids 49382 to 49391 (eight stat variants; the research uses 49382). The wiki's salvage query (snapshot `wiki-sources/salvage-bfeb7ece...`) lists it among the 37 items that salvage into Ball of Dark Energy.
  - A second page says less: wiki "Ball of Dark Energy" (revid 3163955, 2026-06-27) lists guaranteed Balls only from ascended weapons and armor, Finite Result (5) and Upper Bound (9), and gives ascended back items in general "very low chance". Both are logged; the capacitor's own page states the 1 Ball plainly and twice.
  - Ad Infinitum's research (`res/packs/research_layer.json` in the addon repo): counts Balls only from salvaging Finite Result (5) and Upper Bound (9); the capacitor upgrades are listed, no salvage of the capacitor. The pack: Ball of Dark Energy (`item:71994`) comes from salvaging the Ascended Armor / Weapon Chest (DATA_HANDOVER 1) and as a byproduct of salvaging Finite Result (5) and Upper Bound (9) (`config/audit_sources.json` "salvage"); the wiki's own salvage list is not used for it (more than 3 parents, `MAX_SALVAGE_PARENTS`). So the capacitor salvage is counted nowhere.
  - Proposed row change (day work after the owner's yes): one more salvage byproduct in `config/audit_sources.json`: salvaging the Fractal Capacitor (Infused) (after the Ad Infinitum III: Unbound collection has credited it) gives 1 Ball of Dark Energy and 5-9 +1 Agony Infusions. Ad Infinitum's Balls would then be 17 spent, 15 back (was 14), 2 net from ascended chests (was 3). The capacitor is not an ingredient of Ad Infinitum's final recipe as far as the research and the wiki show, so salvaging it costs nothing once the collection has credited it and its skin is unlocked.
- Decision log:
  - D12.1 The raid CM bonus is already in the rows: change anything?
    - Options: a) add +10 per CM boss again; b) no row change, report the check.
    - Pick: b, the rows already hold exactly the wiki's +10 per CM boss (numbers above); the item allows no row change tonight anyway. Confidence high.
    - Impact: none. Undo: none needed.
  - D12.2 Two wiki pages differ on Balls from the capacitor (its own page: 1; the Ball page: back items "very low chance").
    - Options: a) report the capacitor page's 1 Ball as the fact, with the other page noted; b) report "not found".
    - Pick: a: the item's own page states it in its salvage results and again in its notes, naming Ad Infinitum's collection. Confidence medium-high (the Ball page's general line is about ascended back items as a class). The row change stays a proposal.
    - Impact: none tonight. Undo: none needed.
  - D12.3 How to read the current revisions of 50 event pages for D15 after the wiki refused a single revisions query (HTTP 403)?
    - Options: a) retry the same query later; b) ask for the 50 pages as ordinary page lookups, which the cache already uses (50 titles a request, revid and timestamp kept).
    - Pick: b (run 49052848745, success). Confidence high. Undo: none needed.
- Night pack: none for this item.

### D13 Legendary Insight run times: done (listed; no time added, the wiki states none)
- Branch `night-2026-12-13-D13` (record `docs/night/2026-12-13-D13-insight-times.md`, the full list with every page's revid), merged into `night` as 48c6d89. No pack change, so no regression and no publish for this item (plans cannot move: offline build equal to `pack-20261213-0006`, data tests 221 passed).
- In `latest` 32 activities yield Legendary Insight. With a time: the daily raid bounties (45 min) and the 8 raid wings (45 min) with their 6 challenge-mode rows (67.5 min), all owner times from night D2. Without a time: the 16 weekly raid encounters (the former strike missions: Old Lion's Court, Shiverpeaks Pass, Fraenir of Jormag, Voice and Claw of the Fallen, Whisper of Jormag, Boneskinner, Cold War, Forging Steel, Aetherblade Hideout, Xunlai Jade Junkyard, Kaineng Overlook, Harvest Temple, Cosmic Observatory, Temple of Febe, Guardian's Glade, Nexus of Eternity) and the weekly quickplay milestone (6 Insight for 10 quickplay raids).
- Why none was found: each encounter's wiki page (16 pages, fetched tonight) states only time limits: the challenge or legendary mode's (10 to 16 minutes, "Players have 10 minutes to complete the encounter"), single phases (Cold War's 7 minutes for the Minister of Morale, Guardian's Glade's 1-minute survival) or a bonus threshold (Forging Steel: "within 28 minutes" for Fast Completion). None is how long a normal run takes. Strike Mission, Raid, Daily Raid Bounties, Weekly Raids and Legendary Insight state no run time either. No two pages disagree, so there was nothing to choose between.
- For Lead / Planner: the project dataset (`data/fast/` in the addon repo) has a duration for 12 of the 16 encounters (4:00 to 18:00, listed in the record); it has no record for Voice and Claw of the Fallen, Cold War (only its daily), Guardian's Glade and Nexus of Eternity, so those four have no time from any source.
- Decision log:
  - D13.1 Are a mode's time limit or a bonus threshold a run time?
    - Options: a) use them (10 to 16 min, Forging Steel 28 min); b) no: they are caps on challenge modes or phases, and the rows are normal mode; leave the rows untimed.
    - Pick: b, the item says "never a guessed time", and a cap is not a measured or stated duration. Confidence high.
    - Impact: none. Undo: none needed.
- Night pack: none for this item (no pack change).

### D14 Nexus of Eternity, the new convergence: done (already a row since night D4; checked, nothing to add)
- Branch `night-2026-12-13-D14` (record `docs/night/2026-12-13-D14-nexus-of-eternity.md`), merged into `night` as f7ee1d0. No pack change, so no regression and no publish for this item.
- What is there: night D4 (2026-12-09) built Nexus of Eternity exactly like the other two convergences: the normal run (category Convergences, 10 min like the others, starts every 3 hours from 01:00 UTC, once a day: 1 Spirit Shard and 37.5 Fine / 15 Masterwork / 7.5 Rare Rift Essence), the challenge-mode run (CM Convergences, 20 min, the wiki's Gold objective), six Commander's Choice variants of each, and the weekly achievement row. All from the wiki's guaranteed rewards; chance drops stay out.
- Checked tonight: the wiki page "Convergence: Nexus of Eternity" is at revid 3227202 (2026-12-12), the same revision the published pack was built from (`snapshot/wiki-pages`); its start times and rewards match the rows. "Convergence Challenge Mode: Gold" (revid 3205271) still has no contents for the Nexus of Eternity variant, so D4's assumed large chest stays (marked assumed in the config).
- Why the queue had it: N24's note said Nexus of Eternity has "no [fast] record, only the wiki's guaranteed rewards". That is the state of these rows: no project-dataset record, so no gold value per run (the other two convergences get theirs from their record). Nothing in the item asks for more.
- Decision log:
  - D14.1 The row already exists: add another?
    - Options: a) build a second row; b) keep D4's rows, check them against tonight's wiki and report.
    - Pick: b; a second row would count the convergence twice a day. Confidence high.
    - Impact: none. Undo: none needed.
  - D14.2 Its time: not needed; the normal run already has the other convergences' 10 min and the CM run the wiki's 20 min (no new assumption).
- Night pack: none for this item (no pack change).

### D15 Shipwreck Strand and Starlit Weald rows older than 2026-05-12: done (wiki unchanged, revisions logged, no row change)
- Branch `night-2026-12-13-D15` (record `docs/night/2026-12-13-D15-castora-patch-watch.md`: every page, its amount, revid and last edit), merged into `night` as 48fb35f. No pack change, so no regression and no publish for this item.
- Checked: every wiki page behind the two map-event blocks (the events, hearts and bonus chests that pay Aether-Rich Sap or Antiquated Ducats) and the other Castora pages of the two maps (metas, Basilica Vaults, Seer chests, the two currencies, the maps and their achievements), current revisions read tonight. The newest edit of any of them is 2026-11-27, before the rows' snapshot (2026-12-09), so the rows already use the wiki's current amounts; nothing to update from the wiki.
- But most event pages still show the amounts from before the patch. Wiki "Game updates/2026-05-12": "Events rewarding 5 were increased to 10, and those rewarding 15 were increased to 25" (bonus chests of both currencies). 19 of the 28 counted events (13 of 17 on Shipwreck Strand, 6 of 11 on Starlit Weald) still show 5 or 15; 8 of those pages were last edited before the patch, the rest were edited later without the amount changing. Proposal under "For the owner".
- Decision log:
  - D15.1 The event pages are unchanged since the snapshot, but their amounts predate the patch by the wiki's own patch note: update the rows?
    - Options: a) apply the patch note's 5 to 10 and 15 to 25 now; b) no change, log the revisions, propose a) to the owner with its numbers.
    - Pick: b. The item says to update only where the wiki changed and to decide nothing beyond it; a) is a new source rule (a patch note over the event pages), which is the owner's call. Confidence high.
    - Impact: none tonight. Undo: none needed.
- Night pack: none for this item (no pack change).

## Night pack
- Published once at the end, after all four items were merged: run 49053369887 (dispatched on `night` with target `night`, 01:52 to 02:04 UTC, success; "Offline rebuild matches" green, `Publish` to `latest` skipped, "Publish night-pack" green). It committed its snapshot to `night` (30bf155). Release `night-pack` (471699055, pre-release, 12 files): `pack.json` 2,829,256 B, sha256 9bcc5da7a33e..., equal to its checksum file. Against the gated offline build of `night` (4f3a946, itself equal to `latest` `pack-20261213-0006`): legendaries, nodes, activities, festivals and Homestead upgrades equal; only `research_note_gear` differs (the daily live-price list, as for every online build). So `night-pack` now carries the same plan data as `latest`, with tonight's lookup answers and records on top (none of which enters a pack).
- Decision N.1 Publish at all, since no item changed the pack? Options: a) no publish; b) one publish at the end. Pick b: the run's procedure publishes after green merges and D13 / D14 list it in "done when"; it also brings `night-pack` (last published 2026-12-12 with D9 and D10) up to today's data for anyone testing the night DLL. D12 asked for no publish of its own, so none was made per item. Confidence high. Undo: republish from data `main` or ignore `night-pack`.

## Gates and timing
- No remote regression ran tonight: no item changed the pack (each branch's offline build is equal to `pack-20261213-0006` in legendaries, nodes and activities), so no plan could move and the addon gate had nothing to measure. The 4-process night cap trial got no regression timing from this lane tonight.
- Local: data tests 221 passed (on `main` and on the final `night`), offline build about 3 s, equal to `latest`.
- Remote jobs, one at a time: probe runs 49052703332 (about 1 min, failed on one request, see the start of the night) and 49052848745 (about 1 min, success); publish run 49053369887 (12.5 min).

## For the owner
- D15: the wiki's event pages for Shipwreck Strand and Starlit Weald still show the pre-patch amounts (5 and 15) that the wiki's own 2026-05-12 patch note says became 10 and 25. Should the build apply that note for these two currencies until the pages are fixed? It would raise the Shipwreck Strand block from about 46 to 65 Aether-Rich Sap and the Starlit Weald block from about 53 to 67 ducats (record `docs/night/2026-12-13-D15-castora-patch-watch.md`). Also: two near-identical Starlit Weald event pages ("Find and Rescue the Missing Skimmers" / "Find and rescue the missing skimmers") may be one event counted twice.
- D12: add the Fractal Capacitor (Infused) salvage (1 Ball of Dark Energy) as a source for Ad Infinitum? It would lower the Balls Ad Infinitum needs from ascended chests from 3 to 2. HANDOFF Data "Gaps" can drop the raid CM bonus: checked, already in the rows.
- D13: the four weekly raid encounters with no time from any source (Voice and Claw of the Fallen, Cold War, Guardian's Glade, Nexus of Eternity) stay untimed until played; the other 12 have a duration in the project dataset (`data/fast/`).
- Direct game API: not reachable from this session (HTTP 403 from the session proxy). Allowing `api.guildwars2.com` in the session network settings would let the trial run.

# Night 2026-12-12  (status: Promoted 2026-12-12: D9 and D10 promoted to data `main` (fast-forward to `fd384ec`) with all their decisions (owner 08:44, Lead's picks; the six Aurene's weapons 1 to 2 days later in Balanced / Fastest accepted as rounding, N4b); published as `pack-20261212-0901` (run 48954532041); addon baselines accepted on the promoted addon (accept 48953953569 with `--pack data:fd384ecf6`, the same 187 lines as D9's record). D9's 100 waiting entries (D9.3, D9.6, D9.7) go to Planner as day work; branch `night-2026-12-12-D9` kept for the boxes commit `b6ddf34`)
Runs: data https://claude.ai/code/session_01T6dtVnrC3ka9Wh31DKVwBh 00:17-03:12 London (D9 done for 68 sheets, 100 waiting entries left for Planner; D10 done; no open data item left; no hand-over)

Start of the night: the 2026-12-10 report says "Promoted" and data `night` was an ancestor of data `main`, so `night` was reset to data `main` (3b6d0c2) with the lock on top (forced push, as the procedure says; nothing was lost: every old `night` commit is in `main`). Open data items tonight: D9, D10.

## Rule changes
- None.

## Items

### D9 The remaining recipe sheets, and which sheets teach every recipe: done for 69 of the 169 waiting entries (68 sheets), the other 100 wait for Planner with the reason
- Branch `night-2026-12-12-D9` (data repo), merged into `night` as 43e7402. Start: data `data-36-waiting` (the 40 single sheets) merged in (3cdd996).
- Linked tonight (121 recipe links): 24 sheets that teach one recipe a use (12 first-generation gifts, 4 statues, Vial of Liquid Flame, Vial of Quicksilver, Mystic Aspect, Mystic Mote, Paintbrush, the two Trading Post foods, and Recipe: Ascended Inscription, a choice book linked once for Soros' and once for Stonecleaver's inscription, so two of the 169 entries) and 44 sheets that teach several recipes (16 Sheaves of Recipes at Leivas, 25 of Hobbs' Recipe sheets, Recipe: Finite Result / Unbound / Upper Bound at BUY-4373, Recipe: Legendary Obsidian Armor at Lyhr); 20 of them carry `teaches_all`.
- Still waiting (`config/recipe_sheets_waiting.json`, each group says why): the 14 superior sigil sheets and Relic of the Sunless (D9.6), the 72 Boxes of Recipes (D9.7), 12 of Hobbs' sheets whose every recipe other sheets teach too (D9.3) and the free Recipe: Legendary Inscription (D9.4).
- Gates (addon `main` 8020875): regression on the 40 single sheets 3cdd996, run 48905083951, exit 0, 0 failed (66 lines move); accept-run on the vendor multi-recipe batch f265e93, run 48911498171, exit 0, 0 failed (188 lines); final commit ffa2435, accept-run 48916613693, exit 0, all_v2 0 failed, sets_v2 0 failed, Aurora unchanged, **187 lines of 73 legendaries and sets move**. The accept runs were used only to read the full list (the regression prints 20 lines); nothing was committed in the addon repo. The boxes commit 51117d9 was never gated remotely: its accept run 48914597475 was cancelled once the local check had failed (below).
- Data tests 200 passed (3 new for `teaches_all`, 2 changed: a sheet may now be linked to several recipes, and the new waiting group). Offline build: only the linked sheet nodes, the `recipe_sheet` fields and `teaches_all` differ; warnings unchanged.
- Done-when checks: no plan of the 71 moved legendaries leaves a part with a `recipe_sheet` to the player (local `pack_check`, `manual:` lines), and CheckLimits R25 fails nothing in the gate. Pudding pattern: none seen; every "Learn the recipes" step is 1 sheet.
- Plan moves in plain words, largest first (full table: `docs/night/2026-12-12-D9-plan-moves.md` on data `night`):
  - Aurene's Gaze, Wing, Insight, Wisdom, Flight, Voice, Balanced and Fastest: 1 to 2 days later (+3 to +5 h), gold within 3 g. These plans buy the precursor on the Trading Post and buy no sheaf; the smooth plan is the same or shorter (36.1 to 36.1 h for Gaze). Only the rounding to whole runs moves: the daily-limited T4 fractal run ends up setting the finish. This is the known effect N4b (a new offer moves rounded plans), not a cost.
  - Gen-2 legendaries (The Shining Blade, Exordium, Eureka, Pharus, Sharur, Verdarach, Flames of War, Claw of the Khan-Ur, The Binding of Ipos, The HMS Divinity, Shooshadoo, Xiuquatl): two of Hobbs' ascended weapon sheets each (5 g + 10,003 karma, then 10,003 karma + 5 Spirit Shards). Balanced / Fastest +3 to +14 g, up to +1 day; Cheapest -4 to +14 g with the same smooth plan (312 h), so rounding.
  - Legendary Obsidian Armor sheet (50 silver, one sheet for all 18 pieces): the 18 pieces Balanced / Fastest 16 to 24 g cheaper and 0 to 2 h shorter (smooth plan 18.2 to 17.9 h): with the sheet's column the solver picks a mix without the Chest of Legendary Crafting Materials collection and with other Provisioner Token sources (vendor coin 32 g to 8 g on Heavy Cuisses). Why it did not find that mix before was not traced. Cheapest +3 g, +1 h; the three full sets +1 g (one sheet for six pieces).
  - First-generation gifts, statues and vials (10 gold each from Miyani or a Mystic Forge attendant): 21 legendaries, mostly exactly +10 g with the same days. Howler, The Minstrel, The Predator Balanced / Fastest +25 g (the sheet and 8 more Mystic Coins bought, smooth plan +0.1 h); Rodgort Balanced / Fastest +1 day and -5 g; Kudzu and The Flameseeker Prophecies Balanced / Fastest -6 / -7 g; Twilight Cheapest 132 to 129 h and +6 g; Frostfang Cheapest +11 g with no sheet (rounding, smooth plan 124 h both).
  - Mystic Aspect and Mystic Mote (35,000 karma + 25 Piles of Lucent Crystal): Legendary Rune Cheapest 13 to 14 days, 65 to 62 g; Legendary Sigil +1 to +3 g.
  - Fractal sheets (Finite Result, Unbound, Upper Bound, Fractal Relics and coin): Ad Infinitum Balanced / Fastest 671 to 646 g, +1 h (smooth plan 39.1 h both: rounding); Cheapest +1 h, -1 g.
  - Sheaves (35,000 karma + 10 Tales of Adventure) in Cheapest: the 16 Aurene's weapons -9 to +2 g, within 1 h.
  - Paintbrush (5,005 karma): The Dreamer Cheapest +7 g (with the Unicorn Statue sheet).
- No baselines accepted: the data lane does not edit the addon repo. At the promote, accept on the merged commit (the 187 lines above).
- Decision log:
  - D9.1 Where to start?
    - Options: a) link the 169 sheets from scratch; b) merge data `data-36-waiting` (the 40 single sheets, gated green with the new engine by Planner) and go on from there.
    - Pick: b, the queue item says so. One conflict in `config/recipe_sheets_waiting.json` (main had renamed the test branch in a note): the branch's version kept, the rest checked equal. Confidence high.
    - Impact: none by itself. Undo: commit 3cdd996.
  - D9.2 How does the builder know a sheet teaches all its recipes?
    - Options: a) a hand-written flag per sheet in the config; b) read the official API in the builder (`details.type` `Unlock`, `recipe_id` + `extra_recipe_ids`), kept per item in `snapshot/item-unlocks.json` like `item-flags.json`.
    - Pick: b, the queue item says "read from the API in the builder". Only sheets linked to two or more recipes are asked; the two choice books (Dragonsblood Weapon Recipe Book, Recipe: Ascended Inscription) are `Container` and never get it. The snapshot file was seeded from the lookup cache (API answers of 2026-12-10); the publish run refreshes it online. New schema field `teaches_all` on nodes. Confidence high.
    - Impact: no plan move by itself. Undo: commit cb926c4.
  - D9.3 A recipe that several sheets teach (Legendary Inscription and the 7 Mystic Curio recipes in 36 or 37 of Hobbs' sheets, Transcendent Crystal in all 16 Sheaves, Jar of Luminesce Polish and Prismatic Lodestone in 24 boxes, 4 more in two boxes each): which sheet?
    - Options: a) the first sheet met; b) none (the recipe stays without a sheet).
    - Pick: b. The pack names one sheet per recipe, so a) would make a Dragon's Wing plan buy the Dragon's Bite sheaf too for Transcendent Crystal. With b) a plan learns the shared recipe from the sheet it buys anyway; the risk is a plan that crafts only a shared recipe and pays no sheet (not seen). 12 of Hobbs' sheets teach only shared recipes and stay waiting. Confidence medium. "For Planner": a recipe any of several sheets teaches would need an "any of" access node.
    - Impact: in the table above. Undo: commit f265e93 (with the batch).
  - D9.4 Recipe: Legendary Inscription costs 0 karma at Hobbs (wiki vendor row): link it?
    - Options: a) link with no cost; b) leave it out.
    - Pick: b: nothing to pay and a vendor row with no input would be new to the addon. Confidence high. Undo: none needed.
  - D9.5 How does a Box of Recipes come into the plan?
    - Options: a) bought from Hobbs (the wiki's again-from price, the same as the chest); b) opened from the collection chest that holds it (the chest is already a pack node with its achievement reward and Hobbs' row), with the chest's other content as a byproduct (the wiki lists exactly two guaranteed contents for all 72 chests).
    - Pick: b (the game's way). Then taken out again, D9.7. Undo: commit b6ddf34, reverted in ffa2435.
  - D9.6 The 14 superior sigil sheets and Relic of the Sunless.
    - Options: a) keep them linked; b) hold them back.
    - Pick: b. Linked, 18 Cheapest plans leave the sigil (or the relic) itself to the player instead of buying it on the Trading Post (R12 used to swap the craft for a 5-silver Trading Post buy; with the sheet, which costs Symbols of Enhancement / Control or Charms of Skill that Cheapest cannot have, the LP leaves the part, and R12 does not swap a part left to the player). The queue item says no plan may leave a part with a sheet to the player. Found on the local `pack_check` of the batch 1 pack; the regression did not fail on it (the check allows it when the sheet cannot be had). Confidence high. "For Planner": buy the part when its sheet cannot be had.
    - Impact: those 15 sheets wait (`cheapest_leaves_part`). Undo: commit 51117d9.
  - D9.7 The 72 Boxes of Recipes.
    - Options: a) keep them; b) hold back the 10 whose plans fail; c) hold back all 72.
    - Pick: c. With the boxes, 10 gen-1 Cheapest plans leave the precursor the box teaches to the player and CheckLimits R25 fails them (Chaos Gun, Dawn, Dusk, Kudzu / Storm / Bard / Colossus / Hunter Experiment, Perfected Staff, The Lover), and 6 more Cheapest plans (Bolt, Frenzy, Incinerator, Rodgort, The Flameseeker Prophecies, The Moot) leave about 300,000 Magnetite Shards to the player and finish after about 3,300 days (the weekly Fine Rift Essence exchange). Holding only the 10 would leave the 6 broken. Not traced further (hypothesis: the chest is both an achievement reward and the box's only source, and the byproduct makes the solver open many chests). Confidence high that they must wait; the cause is for Planner.
    - Impact: none, nothing of it merged. Undo: nothing to undo (revert ffa2435 brings the boxes back).
  - D9.8 Vendor rows of the new sheets: the walk's own NPC entries (Leivas only at Arborstone, as the walk has her; the wiki also lists the Crystal Cave, which would have needed a new wiki lookup in the build). Prerequisites (Hobbs' sheets after the weapon before them, Lyhr's sheet after Obsidian Armor Crafting) are shown in the vendor's `requires` and the guidance, not modelled, as for the other sheets. Confidence high. Undo: commit f265e93.
- Night pack: published as `night-pack`, run 48919746716 (success; "Offline rebuild matches" green, `Publish` to `latest` skipped). Served `pack.json` 2,693,292 B, sha256 cbe2146aa6c5..., matches its checksum file; its nodes and activities equal the gated build. Superseded by the D10 publish below, which holds D9 too.

### D10 Homestead upgrade facts per station, kept out of planning: done
- Branch `night-2026-12-12-D10` (data repo), commit 939859d (decision D10.1); merged into `night` as e2972c9. Two lookup jobs fetched the API items and the wiki's item variants (probe runs 48905850046, partly failed: two SMW asks too large for the wiki, replaced by run 48905926878, success).
- What changed: a new top-level pack field `homestead_upgrades` (schema in `schema/pack.schema.json`), one entry per station, which the addon does not read yet. Nothing became plannable: the pack's nodes and activities are byte-for-byte the same as without the change (offline build compared), and the 143 trades that need an efficiency upgrade stay out of the plannable sources (they are listed in the field instead).
- Gate: data tests 203 passed (3 new). Addon regression on addon `main` 8020875 with `--pack data:939859d`: run 48919671074, exit 0, no difference from the baselines (all_v2 0 failed, sets_v2 0 failed, Aurora unchanged). Merged `night` (D9 + D10) builds the same nodes and activities as the D9 pack that was gated.
- Plan moves: none (the queue item asks for none).
- The field, per station (`station`, refined `item_id`, `weekly_trades` 200, `weekly_trades_max` 800, `wiki_revid`, `upgrades`, `efficiency_trades`). Every fact and its source:

| Station (wiki revid) | Upgrade | Id | Rarity (API) | Effect | Cost |
|---|---|---|---|---|---|
| Homestead Refinement—Farm (3114660) | Fiber Trade Efficiency | 102728 | Rare | halves the station's prices (one step) | 200 Ursus Oblige + 30 Honey Flower |
| | Fiber Trade Efficiency | 102803 | Exotic | halves the station's prices (one step) | 8 gold + 30 Charged Titan Ore |
| | Fiber Trade Capacity | 103432 | Masterwork | +100 trades a week | 3 gold + 100 Ursus Oblige |
| | Fiber Trade Capacity | 102304 | Rare | +100 | 200 Ursus Oblige + 45 Lowland Pine Log |
| | Fiber Trade Capacity | 103447 | Rare | +100 | 7 gold + 75 Refined Homestead Wood |
| | Fiber Trade Capacity | 102989 | Exotic | +150 | 100 Rotted Titan Amber + 70 Hardened Leather Section |
| | Fiber Trade Capacity | 102883 | Exotic | +150 | 100 Refined Homestead Metal + 250 Gossamer Scrap |
| Homestead Refinement—Lumber Mill (3090511) | Wood Trade Efficiency | 103462 | Rare | one step | 200 Ursus Oblige + 30 Honey Flower |
| | Wood Trade Efficiency | 102537 | Exotic | one step | 8 gold + 30 Charged Titan Ore |
| | Wood Trade Capacity | 102604 | Masterwork | +100 | 3 gold + 100 Ursus Oblige |
| | Wood Trade Capacity | 102576 | Rare | +100 | 200 Ursus Oblige + 45 Lowland Pine Log |
| | Wood Trade Capacity | 103380 | Rare | +100 | 7 gold + 75 Refined Homestead Metal |
| | Wood Trade Capacity | 102351 | Exotic | +150 | 100 Rotted Titan Amber + 70 Hardened Leather Section |
| | Wood Trade Capacity | 102196 | Exotic | +150 | 100 Refined Homestead Fiber + 250 Gossamer Scrap |
| Homestead Refinement—Metal Forge (3090512) | Ore Trade Efficiency | 102415 | Rare | one step | 200 Ursus Oblige + 30 Honey Flower |
| | Ore Trade Efficiency | 102416 | Exotic | one step | 8 gold + 30 Charged Titan Ore |
| | Ore Trade Capacity | 103146 | Masterwork | +100 | 3 gold + 100 Ursus Oblige |
| | Ore Trade Capacity | 103531 | Rare | +100 | 200 Ursus Oblige + 45 Lowland Pine Log |
| | Ore Trade Capacity | 102500 | Rare | +100 | 7 gold + 75 Refined Homestead Fiber |
| | Ore Trade Capacity | 103247 | Exotic | +150 | 100 Rotted Titan Amber + 70 Hardened Leather Section |
| | Ore Trade Capacity | 102653 | Exotic | +150 | 100 Refined Homestead Wood + 250 Gossamer Scrap |

  - Sources: ids and costs from each station page's "Trade Upgrades" table (revids above, lookup cache 2026-12-10). The same rows come from the SMW vendor rows of each upgrade's item variants (`#item1` to `#item5`), matched to ids by the asks `[[-Has subobject::Homestead Upgrade: <kind> Trade <Capacity|Efficiency>]]|?Has game id` (lookup, 2026-12-12); both agree on all 21. Names and rarity: official API `/v2/items` (2026-12-12). Effects: the station pages ("200 trades per account per week... increases by 100 for each Masterwork and Rare capacity upgrade and 150 for each Exotic... Fully upgraded, 800") and the efficiency upgrade pages ("Every ... permanently halves the prices").
  - Note: the Wood and Ore capacity item pages say "+100" per upgrade without the exotic +150; their station pages say +150 for exotics and 800 in all, which only adds up with +150. The station pages were taken.
  - The trades efficiency opens: the walk's own vendor rows with "one" or "two" efficiency upgrades as a requirement (station pages): Farm 58 at one upgrade and 59 at two, Lumber Mill 6 and 6, Metal Forge 7 and 7 (143 in all), each with its inputs, output and own weekly limit. Farm's Potato trade at one upgrade is the same as without (8 Potato), so the walk keeps it among the plannable rows (the wiki: "Potatoes are not discounted with first efficiency upgrade").
  - Left out (none could not be confirmed): which of the two efficiency upgrades a player buys first does not matter in the data (each is one step); the Black Market rows stay as they are.
- Decision log:
  - D10.1 Layout of the field.
    - Options: a) a field on each refined item's node; b) one top-level list `homestead_upgrades`, one object per station with its upgrades (id, name, kind, rarity, `adds_weekly_trades` or `efficiency_step`, cost with pack node ids) and the efficiency trades.
    - Pick: b, as the queue item suggests; a top-level field cannot change how the addon plans nodes, and the addon ignores unknown top-level fields (as `research_note_gear`). Cost node ids are the pack's own (Ursus Oblige is currency 76). Confidence high.
    - Impact: no plan move (regression above). Undo: commit 939859d.
- Night pack: published as `night-pack`, run 48922409851 (success; "Offline rebuild matches" green, `Publish` to `latest` skipped). Served `pack.json` 2,715,008 B, sha256 976b3d122b70..., matches its checksum file; nodes and activities equal the gated D9 build, `homestead_upgrades` present (7 upgrades per station; 14, 117 and 12 efficiency trades), 20 sheets with `teaches_all`. Release 471699055 is still a pre-release with 12 files. `latest` (release 478510311, published 2026-12-11 16:41) was not touched. This pack holds D9 and D10.

## For the owner
- D9, the largest moves come from rounding, not from cost: six Aurene's weapons, Balanced and Fastest, finish 1 to 2 days later although they buy no sheaf (their smooth plans are the same or shorter). It is the known effect N4b (a new offer in the model moves the rounded plan). Keep, or ask Planner to look at it before accepting those lines.
- D9, three things wait for Planner (none is a data question): Cheapest should buy a part on the Trading Post when its sheet cannot be had (14 superior sigils, Relic of the Sunless: D9.6); the 72 Boxes of Recipes break 16 gen-1 Cheapest plans when linked (D9.7, data kept on branch `night-2026-12-12-D9` at b6ddf34); a recipe any of several sheets teaches (Legendary Inscription, the Mystic Curio recipes, Transcendent Crystal) would need an "any of these sheets" link (D9.3).
- D9, the Obsidian pieces get 16 to 24 g cheaper in Balanced and Fastest with a 50-silver sheet added: the solver found a cheaper mix it did not find before; not traced.
- The night start reset data `night` to `main` with a forced push (the procedure); every old `night` commit was already in `main`.
- Tools used tonight that the procedure does not name: `tools/remote.sh accept` runs were used only to read the full list of plan lines (the regression prints 20), and `pack_check` was built and run locally (2 jobs) to trace plans. No baseline or other addon file was committed.

# Night 2026-12-10  (status: Promoted 2026-12-10: D6 and D7 promoted to data `main` (fast-forward to `ba7779d`) with decisions D6.1 and D7.1 (owner 10:14); published as `pack-20261210-1025` (run 48523156249); addon baseline accepted for Klobjarne Geirr Cheapest (regression 48523229168, accept 48524022003), and the published pack plans the same (regression 48525023687 with `--pack latest`, no difference); D8 stopped, branch `night-2026-12-10-D8` kept until Planner reads `own_weekly_cap`)
Runs: data https://claude.ai/code/session_01T6dtVnsn3PaANN1K9RXxY5 02:12-03:36 London (D6 and D7 done, D8 stopped; no open data item left; no hand-over)

Start of the night: the 2026-12-09 report says "Promoted" and data `night` (489c1ad) was an ancestor of data `main`, so `night` was moved forward to data `main` (948ae49) without a forced push. Open data items tonight: D6, D7, D8.

## Rule changes
- None.

## Items

### D6 The five once-a-day crafts carry their daily limit in the pack: done
- Branch `night-2026-12-10-D6` (data repo): commit b574816 (decision D6.1); merged into `night` as ab6cfe6. The API answer was fetched by one lookup job (run 48454806979, commit 01b97f0).
- What changed: every craft recipe of Charged Quartz Crystal, Glob of Elder Spirit Residue, Lump of Mithrillium (two recipes), Spool of Silk Weaving Thread and Spool of Thick Elonian Cord has `max_crafts_per_day: 1`. The official API's list (`/v2/dailycrafting`, fetched 2026-12-10) has exactly these five; a test compares our list (`config/daily_crafts.json`) with the cached answer. The API gives names, not item ids, so the ids are matched by name.
- Gate: data tests 171 passed (3 new). Offline build: only the new field on those six recipes differs, warnings unchanged. Addon regression on addon `main` 5a189b1 with `--pack data:b574816`: run 48454981719, exit 0, no difference from the baselines (all_v2 0 failed, sets_v2 0 failed).
- Plan moves: none. No baselines accepted.
- Decision log:
  - D6.1 What is the field called?
    - Options: a) `daily_cap: 1`, as the queue item names it; b) a new field, `max_crafts_per_day: 1`, on each recipe, shared by all recipes of the item.
    - Pick: b. The queue item assumes the addon ignores the field for now, but it already reads `daily_cap` on a craft recipe as that recipe's own limit (`Engine.cpp` lines 837 and 922). Lump of Mithrillium has two recipes (one for Jeweler, one for the other disciplines), so `daily_cap` on both would let a plan craft two a day. Read from the code, not tried. The new name follows `max_runs_per_day` on activities. Confidence high.
    - Impact: none on plans until Planner reads it.
    - Undo: commit b574816.
- For Planner: when the addon reads `max_crafts_per_day`, the limit must stay one per item across its recipes; then the list `kTimeGatedCrafts` can go.
- Night pack: published as `night-pack`, run 48458465566 (success, "Offline rebuild matches" green, `Publish` to `latest` skipped). Served `pack.json` 2,535,733 B, sha256 ef7d1d0b7398..., matches its checksum file; its nodes and activities equal the gated build (the Research Note gear list has today's prices). `latest` has the same release and file ids and sizes as before.

### D7 Janthir map mastery times: done
- Branch `night-2026-12-10-D7` (data repo): commit ad3e5bf (decision D7.1); merged into `night` as 1513916.
- What changed: Lowland Shore Mastery (8275) and Janthir Syntri Mastery (8273) are planned as 6 steps of 50 minutes, 5 hours each, like the Castora masteries.
- Gate: data tests 172 passed (1 new). Offline build: only the steps and minutes on the rewards of these two achievements differ. Addon regression on addon `main` 5a189b1 with `--pack data:de54504`: run 48460204954, exit 0, 0 failed; the only line that differs from the baselines is Klobjarne Geirr Cheapest. Source audit of Klobjarne Geirr (run 48463547093; it ends red because the legendary still has open flags): the `UNTIMED` lines of both masteries are gone; the three of the memory achievements (8449, 8442, 8505) stay, they are DATA_HANDOVER 34.
- Plan moves: Klobjarne Geirr Cheapest, 73 days as before, 264 -> 265 h, 364 -> 363 g. Balanced and Fastest do not use the masteries and stay the same.
  - The queue expected about +5 hours. The masteries do add 5 hours (each was 2.5 h, from the checker's stand-in of 10 steps of 15 minutes). But the planner also settled on a different mix of farm runs that is 3.6 hours shorter (249.7 -> 246.1 h): 4 fewer runs of Into the Spider's Lair, no Rift Tier 1, 2 and 3 farm hours, no Aetherblade Assault, one Dragon's End farmtrain fewer, one Bava Nisos farmtrain more. Net 263.9 -> 265.3 h. Why the planner did not find the shorter mix before was not looked into.
  - No baseline accepted: the data lane does not edit the addon repo. At the promote, accept that one line in `all_v2`.
- Decision log:
  - D7.1 Put the time on the two named rewards only, or on every reward of the two masteries?
    - Options: a) only Standing Stones Timepiece and Bearkin War Helm Choice Box; b) all eight pack items the two masteries give (also Curious Lowland Honeycomb, Honey Flower, Lowland Pine Log, Curious Mursaat Currency, Rotted Titan Amber, Charged Titan Ore).
    - Pick: b, because the time belongs to the achievement, the existing list works that way and the Castora masteries already do it. Confidence high.
    - Impact: the one plan line above.
    - Undo: commit ad3e5bf.
- For Planner: in that audit two accepted lines ask for a re-check (Philosopher's Stone, Seasoned Wood Plank) and four are no longer needed (Platinum Ore, Iron Ingot, Pile of Radiant Dust, Large Claw), all from the changed Cheapest route. The accepted file was not changed.
- Night pack: published as `night-pack`, run 48463846402 (success, "Offline rebuild matches" green, `Publish` to `latest` skipped). Served `pack.json` 2,535,952 B, sha256 82c77052c0af..., matches its checksum file; its nodes and activities equal the gated build. Release 471699055 is still a pre-release with 12 files. `latest` has the same release and file ids and sizes as before the night. This pack holds D6 and D7, not D8.

### D8 Homestead refining stations share one weekly limit each: stopped
- Reason: a trade in the addon can hold only one weekly limit, which is the item's own stop condition. As soon as a trade has a shared limit (`cap_group`), the addon uses its `weekly_cap` as the shared limit and no longer gives the trade a limit of its own (`src/plan/v2/Engine.cpp` lines 924 and 983-986). So 200 trades a week per station and 100 a week per crop cannot both hold. This is Planner work. Not merged, not in the night pack.
- What was tried: the data side is built on branch `night-2026-12-10-D8` (commit d48b506, with `night` merged in as 5818303): the 72 material trades without an upgrade share 200 a week per station, the 143 trades that need a Trade Efficiency upgrade are out, the Black Market and the achievement rewards are untouched, and the wiki's limit per material is kept in a new field `own_weekly_cap` that the addon does not read yet. Data tests 173 passed; only the three Refined Homestead items differ.
- Measured with the source audit of Klobjarne Geirr only (run 48465420187, `--pack data:5818303`; no full regression, because nothing is merged):

| Strategy | `night` with D7 | With the D8 branch |
|---|---|---|
| Cheapest | 73 days, 265.3 h, 236 g Trading Post | 97 days, 280.1 h, 237 g |
| Balanced | 27 days, 53.5 h, 1,039 g | 27 days, 54.0 h, 1,071 g |
| Fastest | 27 days, 51.3 h, 1,048 g | 27 days, 54.0 h, 1,071 g |

- The shared limit works (the plans move). The lost limit shows in Balanced and Fastest: both make all 1,000 Refined Homestead Fiber from Raspberries in 27 days, 200 trades in each of 5 weeks, where the game allows 100 a week per crop. For ores and logs the lost limit does not matter: 250 a week per material can never be reached under 200 a week per station.
- These numbers are not the owner's what-if (60 to 64 days): that one was on top of other fixes that are not in yet (DATA_HANDOVER 31 and others).
- Decision log:
  - D8.1 Merge the shared limit without the limit per crop, or stop?
    - Options: a) merge, crops wrong by up to double; b) stop and keep the branch.
    - Pick: b, the queue item says so. Confidence high.
    - Impact: none, nothing merged.
    - Undo: nothing to undo; the branch can be dropped.
- Next: Planner reads `own_weekly_cap` as the trade's own weekly limit next to the shared one; then the branch can be gated in full and merged.

## For the owner
- Nothing to decide and no guardrail in the way. D8 needs the small Planner change above before it can land.

# Night 2026-12-09  (status: Promoted 2026-12-09: D4 promoted to data `main` (fast-forward to `36c1d22`) with decisions R0.1, D4.1, D4.2 (Nexus of Eternity challenge-mode Gold chest assumed large, kept by the owner 09:52 until there is data), D4.3; not published to `latest` until the Planner's `AddVault` merge (owner 2026-12-08 23:18))
Runs: data https://claude.ai/code/session_01T6dtVoAYrSPxRJHeKQacfn 01:29-03:15 London (queue done: D4 was the only open data item; no hand-over)

Start of the night: the 2026-12-08 report says "Promoted", so data `night` (was d9dac3e) was reset to data `main` (6c8dabd) and the lock put back on top. Data `main` holds only the 2026-12-07 report, so the 2026-12-08 section was carried over from the old `night` (20e87d6) below this one (decision R0.1). The open data items tonight: D4. D5 was done by the day Data chat (status "done 2026-12-09 00:3x"), so this run does not take it.

## Rule changes
- None.

## Items

### D4 Convergence weekly challenge-mode containers and the Nexus challenge-mode gold chest: done
- Branch `night-2026-12-09-D4` (data repo): commits f8ab5f2 (decision D4.1), c68830c (decision D4.2); merged into `night` as f6401cd. The night-pack publish committed its snapshot to `night` as d802415 (only `snapshot/research-note-gear.json`, today's prices).
- Gate: data tests 168 passed (2 new in `tests/test_convergences.py`). Offline build: 206 legendaries, 2,011 nodes, 821 activities, warnings unchanged; against data `main` (6c8dabd) only 9 activities differ: the Nexus of Eternity challenge-mode row and its 6 choice-chest variants (yields and guidance), and the Outer Nayos and Mount Balrior challenge-mode rows (guidance only). Addon regression on addon `main` 326f456 with `--pack data:c68830c`: run 48206146872, exit 0, native tests passed, all_v2 0 failed, sets_v2 0 failed, no FAIL line. Because data `main` already holds D5 (Laurels) and `latest` does not, the regression's differences mix D5 and D4; D4's own moves were isolated with two accept runs printed in scratch copies (not committed, the data lane does not edit the addon repo): 48213475550 (`--pack data:6c8dabd`, data `main` without D4; its lists equal those of D5's accept run 48187447158) and 48210027646 (`--pack data:c68830c`). Routes checked with single-goal `pack-check` runs on both packs (Obsidian Heavy Helmet, Kamohoali'i Kotaki, Wages of Stars; a first try, run 48216782033, stopped at once on a wrong prices path and was run again). Every job ran under the night cap (2 processes), one at a time.
- Night pack: published as `night-pack`, run 48217766387 (success; "Offline rebuild matches" green; `Publish` to `latest` skipped). Release 471699055 is still a pre-release, not a draft, not latest, 12 files; the served `pack.json` (2,535,648 B, sha256 1f0e95a2719e...) matches `pack.json.sha256`. It equals the gated offline build of f6401cd except `generated_at` and the Research Note gear list (today's prices; that list moved no plan in D5's gate either). `latest` untouched: release 474074193, every file with the same id and size before and after, still the repo's Latest.
- Note: data `night` was reset to data `main`, so this night pack also carries D5's Laurel sources (data `main`, not in `latest` yet) and no longer the raid wings of D2 (day work gates those with `--pack data:6651c76`).

What the wiki says (lookup cache and `snapshot/`, nothing fetched tonight: every page was cached within 7 days):

| Container | Where from | What it holds | Counted? |
|---|---|---|---|
| Magnificent Convergence Extraction (103848; wiki revid 3207901, drop rate 3213406) | (Weekly) Challenge Mode Convergences: Outer Nayos (8464: 5 different CM bosses a week; 2 containers and 10 Pieces of Rare Unidentified Gear) and Mount Balrior (8776: 3 different CM bosses; 1 container and 5 gear); achievement pages 3212703 and 2975058 | 2 gold, 2 Thimbles of Liquid Karma, two random drops. In 38 recorded openings: 73 of the 76 drops were Pieces of Rare Unidentified Gear, one opening gave 3 Supreme Runes of Holding, one a Pile of Regurgitated Armor, one a Tequatl's Hoard | No (D4.1) |
| Marvelous Convergence Extraction (110244; revid 3221447, drop rate 3222639) | (Weekly) Challenge Mode Convergences: Nexus of Eternity (9422: one CM clear a week; 1 container and 3 gear); page 3206048 | 2 gold, 2 Thimbles of Liquid Karma, two random drops (8 openings: 15 of 16 rare gear, 1 Supreme Rune of Holding) and one armor token of 20 (Restless Captain, Extremis, Forge Guard's, Tenebral Ward shoulders / gloves / leggings / boots) | No (D4.1) |
| Convergence Challenge Mode: Gold, Nexus of Eternity variant (110173) | Nexus of Eternity CM under 20 minutes, once a day | Unknown: the wiki's Gold page (revid 3205271, last edited 29 September 2026) marks this variant as a stub, noted "Both daily and first time completion"; the Nexus event page (3223941) only names the chest | Yes, assumed (D4.2) |

Plan moves from D4 alone (data `main` against data `main` + D4; 223 legendary strategy lines in 134 legendaries and 6 set lines moved; summed over all lines 13 days and 123 hours less and 214 g more spend). The cause of all of them: the Nexus of Eternity challenge-mode run now gives 204 Fine, 82.5 Masterwork and 39 Rare Rift Essence in 20 minutes (was 93 / 37.5 / 18), plus its daily choice. Plans that need rift essence (Obsidian armor through Gift of Expertise, 12 Amalgamated Rift Essence each) or turn it into materials at Gharr Leadclaw / the Wizard's Tower exchange (Trade Contracts, Tyrian Defense Seals, Trophy Shipments, Calcified Gasps, Mystic Clovers) now run that CM instead of open-world Rift farms and fillers. Largest first:
1. Obsidian armor, Balanced and Fastest. Full sets (Heavy, Light, Medium): 41 days both, 120 -> 117 h, 1,679 -> 1,601 g. Single pieces: the 9 big pieces 27 -> 25 h, 234 -> 284 g; the 9 small pieces Fastest 26 -> 23 h, 227 -> 241 g, Balanced 26 -> 25 h, 227 -> 193 g; finish days unchanged. Route checked on Obsidian Heavy Helmet, Balanced: the plan now runs the Nexus CM 5 times (3 with the 40 Masterwork choice, 2 with the 100 Fine choice) and drops 2 Rift Tier 1 farms, a Rift Tier 2 farm, Dragon's End, the Wyvern Matriarch and a few fillers: 26.6 -> 24.5 h. The dropped farms also dropped the unidentified gear the plan salvages for Essences of Luck, so it buys 3,307 Pieces of Unidentified Gear (57 g) and spends 189 -> 243 g on the Trading Post: the gold column is spend, not net, and the plan's balance after its own loot sales falls from 93 g to 43 g. The set plans share the CM runs between six pieces, so there the essence saves gold as well as time.
2. Wages of Stars, Balanced and Fastest: same 27 days and 95 h, 2,217 -> 2,182 g and 2,214 -> 2,179 g. Route checked (Balanced): its one daily Nexus run with the 20 Rare Rift Essence choice becomes the CM run with the same choice (59 Rare, 204 Fine, 82.5 Masterwork); the extra essence buys Mystic Clovers and materials at the Wizard's Tower exchange, so it buys 15 fewer Mystic Coins (30 g) and opens fewer Fractal Relic bags; hours unchanged (fractals give way to more Dragonfall champtrain and Boneskinner runs).
3. Generation 1 weapons, Balanced and Fastest, one day sooner: Kamohoali'i Kotaki 9 -> 8 days, 33 -> 31 h, 757 -> 768 g; The Predator 9 -> 8 days, 32 -> 30 h; Rodgort 9 -> 8 days, 34 -> 32 h; The Juggernaut 9 -> 8 days, -1 h, +1 g; The Flameseeker Prophecies 9 -> 8 days, -1 h, +1 g; Frenzy 31 -> 30 h, +13 g; Sunrise 32 -> 31 h, +11 g. Route checked on Kamohoali'i Kotaki (Balanced): one Nexus CM run with the 100 Fine choice replaces a Rift Tier 1 farm hour and a Farmtrain hour (the essence goes to Trade Contracts, Tyrian Defense Seals and Trophy Shipments at Gharr Leadclaw); 32.6 -> 30.6 h, the finish moves from day 9 to day 8 (the gate is now Eternal Ice Shard, 8 days); the dropped hours also dropped loot, so 9 g more on the Trading Post.
4. Cheapest: 13 lines, all within 2 hours and 1 g: Incinerator 40 -> 39 days, Vision 88 -> 87 days, The Minstrel and Nevermore -2 h, Perfected Envoy Boots 8 -> 9 days (-1 g), the rest 1 hour either way.
5. Everything else (about 170 lines, mostly the Hero's and Perfected Envoy armor pieces and Aurene, Gen 2 and Gen 3 weapons): rounding moves of 1 hour or 1 to 3 g, no finish day changed except Eureka Balanced and Fastest 14 -> 13 days (-1 h). Schedule slips: Eureka Balanced now ends a day after its finish day (+14 for +13); Frostfang Cheapest no longer slips (was +33 for +32); legendaries 25 -> 29 of 618 plans end after their finish day.
6. Aurora gate test (aurora_v2): totals unchanged in all three strategies (Cheapest 213 g 49.6 h, Balanced 434 g 24.7 h, Fastest 446 g 24.5 h); only Fastest's gate label changed (Aetherblade Hideout CM to Kaineng Overlook CM, both Magnetite Shard).

Decision log:
- R0.1 Keep the 2026-12-08 report on `night` after the reset (first run of the night).
  - Options: a) reset `night` to data `main` as the procedure says and carry the report file over (the 2026-12-08 section from the old `night` 20e87d6, the 2026-12-07 section as on `main`); b) reset and start the report from `main`'s copy, which has only the 2026-12-07 night.
  - Pick: a, because data `main` lacks the 2026-12-08 section (D3 was promoted as ab15f28, not by merging `night`), and b would leave that night's record only in an unreferenced commit. Confidence high.
  - Impact: none on the pack; the old `night` head d9dac3e is no longer on a branch (its items are on `main` (D3) and on `night-2026-12-08-D2`).
  - Undo: commit 1fbe140 (lock and report only).
- D4.1 Weekly challenge-mode containers (Magnificent, Marvelous Convergence Extraction): count them or not?
  - Options: a) count nothing, name the weekly achievement and its rewards in each CM row's guidance, checked against the achievement's tier rewards at build time; b) add a weekly row per map with the one pack node among the chance drops (Supreme Rune of Holding, about 0.08 a container); c) count the 2 gold (Coin) and the karma.
  - Pick: a, because nothing in the containers is a legendary material in the pack (rare gear, Thimbles, armor tokens of pieces the pack does not plan); the only pack node among the drops, Supreme Rune of Holding, is an input of nothing in the pack and comes once in 38 openings; and the queue says to follow the other Convergence rows, which count neither gold nor karma (the daily 2 gold and 2,000 karma are not counted either). Confidence high.
  - Impact: guidance text on the three CM rows only; no plan moves.
  - Undo: commit f8ab5f2.
- D4.2 Nexus of Eternity challenge-mode Gold chest (110173), whose contents the wiki does not list.
  - Options: a) assumed the large chest (6 drops: 111 Fine, 45 Masterwork, 21 Rare at the midpoints); b) assumed the small chest (2 drops: 37 / 15 / 7); c) keep it uncounted.
  - Pick: a, "assumed", because the wiki notes this one variant serves both the daily and the first-time completion, and on Outer Nayos and Mount Balrior the variant given for a first-time completion is the large one; the map has a single CM boss (Vloxx), whose one clear also completes its weekly CM achievement. Confidence low (no opening is recorded on the wiki). Option c is what the plans did before (the moves above are the difference); b would give roughly a third of these moves.
  - Impact: the plan moves above.
  - Undo: commit c68830c, or set `cm.gold` for Nexus of Eternity back to `{}` (or `{"small": 1.0}`) in `config/convergences.json`.
- D4.3 Publish the night pack although it now also holds D5's Laurels and no longer D2's raid wings.
  - Options: a) publish from `night` as it stands (reset to data `main` plus D4), as step 8 of the night procedure says; b) skip the publish.
  - Pick: a, because the queue item asks for it and says nothing waits on `night-pack` (day work gates the raid wings with `--pack data:6651c76`); only the night DLL reads it. Confidence medium (see "For the owner" on the Wizard's Vault weekly).
  - Impact: the night DLL plans with D5 and D4.
  - Undo: republish `night-pack` from another commit.
- Night pack: published as `night-pack`, run 48217766387.

## For the owner
- D4.2 is an assumption with no opening on the wiki: the Nexus of Eternity challenge-mode Gold chest is counted as the large chest (111 Fine, 45 Masterwork, 21 Rare Rift Essence a day). It makes Obsidian armor plans about 2 to 3 hours shorter. If you open one in game, the real contents settle it (one line in `config/convergences.json`).
- The night pack now carries D5's Laurel sources (the activity `wv_weekly`). D5's note says the addon's `AddVault` must merge into that id before `latest` gets it; a night DLL without that fix, on an account whose Wizard's Vault was read, would show the weekly objectives twice. Check before installing the night DLL with this pack.
- No wiki fetch was needed tonight; no remote job ran outside the night cap.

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
