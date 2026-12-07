# Trader names on Crafting vendor links (Data, 2026-12-07)

Crafting > Vendor shows a trader and pastes "[&waypoint] Trader, Area" (or opens the trader's wiki page when there is no waypoint). Some of those traders were wrong. Checked every vendor row against the wiki (data repo `snapshot/` and the lookup cache; new asks in probe run 47803616436).

## Data pack (this repo): fixed

Every pack vendor row names an NPC that sells that item for that cost on the wiki, except five names that were wiki stock subpages, not NPCs. `tools/wiki_sources.py` `trader_names` now folds a page in the wiki's "Vendor merchandise subpages" category into its NPC (12 nodes change, nothing else):

| Pack showed | Now | Rows |
|---|---|---|
| Gharr Leadclaw/Bulk Exchanges | Gharr Leadclaw | Crystalline Ore, Tenebrous Crystal, Shimmering Crystal, Eternal Ice Shard, Hatched Chili |
| Gharr Leadclaw/Weekly, Map Currency & Essence | Gharr Leadclaw | Gift of Skywatch Archipelago, Gift of Amnytas, Gift of Inner Nayos |
| Lionguard (Skirmish Merchant)/Others | Lionguard (Skirmish Merchant) | Obsidian Shard, Mist Band (Infused), Mist Pendant, Emblem of the Conqueror |
| Mercenary (Skirmish Merchant)/Others | Mercenary (Skirmish Merchant) | same four |
| Skirmish Supervisor/Others | Skirmish Supervisor | same four |

Shopping's "bought" ticks are keyed by trader name: a tick already set on one of these rows shows unticked once.

Checked and correct: BUY-4373 and INFUZ-5959 are the NPCs' real names (wiki NPC pages, category Golems / Merchants). Objects that sell (Gem Store, Coin Machine, Homestead Refinement) are named as the wiki names them.

## [fast] overlay (addon repo): listed, not fixed here

The overlay's exchange rows (`res/packs/fast_overlay.json` `conversions`, built by `tools/fast_overlay.py` from the [fast] Notes column) carry the trader as [fast] wrote it. 179 of 197 rows name no single NPC that sells the offer on the wiki. The trader the wiki names for each row, with its area, is in `docs/overlay_vendor_names.json` (`suggested_npc`, `wiki_sellers`, `suggested_locations`); the overlay fix reads it in the addon repo (HANDOFF Data).

| [fast] trader | Wiki seller | Rows | What is wrong |
|---|---|---|---|
| Merchant | Manfred Njallson (Lion's Arch Aerodrome) | 13 | Tyrian Exchange Vouchers and Rift Essences for Magnetite Shards: the owner's "tier materials to Aerodrome" link; generic name |
| Vendor | Festival Rewards Vendor (Weekly), Karmic Converter, Festival Rewards Vendor (Festival Rewards), Ash Legion Provisioner | 21 | generic name |
| Gharr Leadclaw / Portable Wizard's Tower Exchange | Gharr Leadclaw (Outer Ring) | 68 | two traders in one name |
| Gharr Leadclaw / Portable Wizard's Tower Exchange | Portable Wizard's Tower Exchange | 2 | Gharr does not sell these (Janthir boxes) |
| Gharr Leadclaw | Portable Wizard's Tower Exchange (or Wizard's Gobbler) | 17 | Gharr does not sell the Imperial Favor and Trade Contract exchanges |
| LS3 UM Vendors, Ember Bay UM Vendor | Natto and the other Ember Bay / LS3 Unbound Magic vendors | 3 | group name |
| LS4 Vendors | Alaleh and the other LS4 Volatile Magic vendors | 5 | group name |
| Mehmet (Lily of the Elon) and PoF Heart Vendors | the heart vendors per crate family (Cowrie League, Hamaseen, House of Daoud), Mehmet included | 15 | group name |
| Portable Magnetite Shard Exchange / Scholar Glenna | Basic Magnetite Exchange Operative, Scholar Glenna | 1 | two traders in one name |
| Fort Trinity Karma Vendor | Fort Trinity karma vendors (Agent Crandle and others) | 1 | group name |
| Charity Corps Seraph: Wintersday Crafting | Charity Corps Seraph (Wintersday Crafting) | 1 | page name |
| BUY-2046 Vendor PFR | BUY-2046 PFR | 1 | page name |
| Scavenger Rakatin (Collector's Provisioner Token Exchange), Skritt Trader | Scavenger Rakatin, Skritt Trader (Lion's Arch) | 2 | not the NPC page name |
| Raven, Shiverpeaks, Whisper | none: Vigil Emissary Chest is a chest in the world | 3 | not a trader |
| BUY-4373 (Deeply) Discounted key | none on the wiki for the cracked encryption (owner rows) | 2 | trader is BUY-4373 |
| Gharr Leadclaw, Gharr / Portable, Vendor | none found for Sigil Bag / Trophy Bag rarity rows | 24 | look up by the wiki's item names |

[fast] swaps the plain and Karmic crafting bag names: the Fractal Reliquary sells the plain bags for Fractal Relics, the Wizard's Tower exchanges sell the Karmic ones for map currencies and karma (the table matched either name).
