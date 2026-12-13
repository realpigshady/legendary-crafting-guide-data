# Night 2026-12-13, D13: Legendary Insight sources and their run times

Pack checked: `latest` = `pack-20261213-0006` (data `main` `d12759a0`), node `currency:70` (Legendary Insight). Wiki pages read through the lookup cache, probe run 49052703332 (2026-12-13 01:45 UTC). Result: no time added. The wiki states no run time for any source that has none; what it does state are time limits of challenge or legendary modes and of single phases, which are caps, not run times, and do not apply to the normal-mode rows.

## Sources with a time (unchanged)

| Activity | Insight | Limit | Time | Source of the time |
|---|---|---|---|---|
| `li:daily_raid_bounties` Daily raid bounties (4 encounters) | 4 | once a day | 45 min | owner 2026-12-05 (all four with group finding), night D2 |
| `loc:spirit_vale` | 4 | once a week | 45 min | owner 2026-12-05 (wing average with fights, events and organising), night D2 |
| `loc:salvation_pass` | 3 | once a week | 45 min | same |
| `loc:stronghold_of_the_faithful` (and `:cm`) | 4 | once a week, shared with its CM row | 45 (CM 67.5) min | same; CM = 45 x 1.5 (owner 2026-12-06) |
| `loc:bastion_of_the_penitent` (and `:cm`) | 4 | same | 45 (67.5) min | same |
| `loc:hall_of_chains` (and `:cm`) | 4 | same | 45 (67.5) min | same |
| `loc:mythwright_gambit` (and `:cm`) | 3 | same | 45 (67.5) min | same |
| `loc:the_key_of_ahdashim` (and `:cm`) | 3 | same | 45 (67.5) min | same |
| `loc:mount_balrior` (and `:cm`) | 3 | same | 45 (67.5) min | same |

## Sources without a time (left untimed; DRF fills them as played)

All are once a week, 1 Insight each, category Strikes, unless noted. "Wiki" is the encounter's page (revid, last edit); "project dataset" is the Duration of the matching record in the addon's `data/fast/dataset.json.gz`, which the overlay already brings to the addon (not a wiki source, so not used here).

| Activity | Wiki page (revid, date) | What the wiki says about time | Project dataset |
|---|---|---|---|
| `loc:old_lion_s_court` | Old Lion's Court (3193785, 2026-09-12) | "Players have 13 minutes to complete the encounter" (challenge / legendary mode section only) | 8:30 |
| `loc:shiverpeaks_pass` | Shiverpeaks Pass (3174553, 2026-07-28) | nothing | 5:00 |
| `loc:fraenir_of_jormag` | Fraenir of Jormag (3187675, 2026-08-25) | nothing | 4:00 |
| `loc:voice_of_the_fallen_and_claw_of_the_fallen` | Voice of the Fallen and Claw of the Fallen (3193783, 2026-09-12) | nothing | no record |
| `loc:whisper_of_jormag` | Whisper of Jormag (3187685, 2026-08-25) | nothing | 5:30 |
| `loc:boneskinner` | Boneskinner (3174556, 2026-07-28) | nothing | 4:30 |
| `loc:cold_war` | Cold War (3227222, 2026-12-12) | "subduing the Minister of Morale within 7 minutes" (one phase's limit) | no record (only "Cold War (Daily)") |
| `loc:forging_steel` | Forging Steel (3174559, 2026-07-28) | "completing the mission within 28 minutes" earns the Fast Completion bonus; 10 minutes of preparation, 4 and 2 minute contests (phase limits) | 18:00 |
| `loc:aetherblade_hideout` | Aetherblade Hideout (3193768, 2026-09-12) | "Players have 10 minutes" (challenge mode) | 5:30 |
| `loc:xunlai_jade_junkyard` | Xunlai Jade Junkyard (3204572, 2026-09-28) | "Players have 10 minutes" (challenge mode) | 7:00 |
| `loc:kaineng_overlook` | Kaineng Overlook (3227204, 2026-12-12) | "Players have 16 minutes" (challenge mode) | 8:00 |
| `loc:harvest_temple` | Harvest Temple (3203654, 2026-09-26) | nothing (effect durations only) | 10:00 |
| `loc:cosmic_observatory` | Cosmic Observatory (3201669, 2026-09-23) | "Players have 10 minutes" (challenge mode) | 6:00 |
| `loc:temple_of_febe` | Temple of Febe (3172094, 2026-07-21) | "Players have 10 minutes" (challenge mode) | 7:30 |
| `loc:guardian_s_glade` (Kela) | Guardian's Glade (3202905, 2026-09-25) | one 1-minute survival phase | no record |
| `loc:nexus_of_eternity` (Vloxx) | Nexus of Eternity (3226494, 2026-12-10) | enrage timer none in normal mode; "Players have 10 minutes" in challenge and legendary mode | no record |
| `li:weekly_quickplay_raid_milestones` (6 Insight, 10 quickplay raids, category Strikes) | Raid (3221368, "Quickplay mode"), Legendary Insight (3217600), Weekly Raids (3119377) | nothing: quickplay pairs a random encounter; no time per run or for ten | the per-encounter "(Quickplay)" records, no milestone record |

Also read, no time stated: Strike Mission (3227168, 2026-12-12), Raid encounter (redirects to Raid), Daily Raid Bounties (3217330, 2026-11-10).
