# Night 2026-12-13, D14: Nexus of Eternity, the new convergence

Result: nothing to add. Nexus of Eternity has been a convergence row like Outer Nayos and Mount Balrior since night D4 (2026-12-09, `tools/convergences.py`, `config/convergences.json`), and the rows in `latest` (`pack-20261213-0006`) match the wiki page as it is tonight. The queue item came from N24's note "Nexus of Eternity has no [fast] record, only the wiki's guaranteed rewards", which describes these rows: wiki rewards, no project-dataset record.

## Wiki pages (current revision checked tonight)

- Convergence: Nexus of Eternity, revid 3227202 (2026-12-12 01:09 UTC), fetched tonight (probe run 49052703332); the same revid is in `snapshot/wiki-pages`, so the published pack was built from it. Start times 01:00, 04:00, ..., 22:00 UTC (every 3 hours), as in the row. Daily bonus chest: Commander's Choice Chest (once a day per account), 1 Spirit Shard; repeatable map meta reward: Rift Essence (25-50 Fine, 10-20 Masterwork, 5-10 Rare with Convergence Mastery).
- Convergence: Nexus of Eternity Commander's Choice Chest, revid 3196345; Convergence: Nexus of Eternity (achievements), revid 3206048; Convergence Challenge Mode: Gold, revid 3205271: its Nexus of Eternity variant is still a stub with no contents ("section-stub ... Nexus of Eternity variant"), so night D4's assumption (the large chest) stands.

## Rows in `latest`

| Row | Category | Time | Yields (per run) | Limits |
|---|---|---|---|---|
| `evt:public-con:nexus_of_eternity` | Convergences | 10 min (activity catalog, the same 10 as the other two convergences; wiki event timer for the starts) | 1 Spirit Shard, 37.5 Fine / 15 Masterwork / 7.5 Rare Rift Essence | once a day; starts every 3 h from 01:00 UTC |
| `evt:public-con:nexus_of_eternity:cm` | CM Convergences | 20 min ("the Gold objective is under 20:00", wiki) | 1 Spirit Shard, 204 / 82.5 / 39 Rift Essence (run + Gold, Silver, Bronze chests; Gold assumed large) | once a day, same group as the normal run |
| 6 choice variants each (`:hc-<item>`, `:cm:hc-<item>`) | as above | as above | plus the Commander's Choice option: 1 Amalgamated Gemstone, 100 Fine / 40 Masterwork / 20 Rare Rift Essence, 30 Shadowstone Fragment, 30 Shadowstone Research Data | one choice chest a day (`convergence-nexus-of-eternity-choice`) |
| `cw:nexus_of_eternity_weekly` | Convergences | untimed (its 3 runs are the event's own) | 787.5 / 315 / 157.5 Rift Essence | once a week |

Chance drops stay out (HANDOFF Data "Gaps"). What the row does not have, unlike Outer Nayos and Mount Balrior: a project-dataset record (`same_as`), so it carries no gold value of the run; the choice variants exist because of that (the two others take the choice through their record).
