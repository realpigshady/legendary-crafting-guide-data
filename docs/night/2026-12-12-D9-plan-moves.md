# Night 2026-12-12, queue D9: plan moves of the recipe sheets linked tonight

Data branch `night-2026-12-12-D9` (final commit `ffa2435`), merged into data `night`. Gate: addon `main` `8020875`, `tools/remote.sh accept --pack data:ffa2435` run 48916613693 (exit 0; all_v2 0 failed, sets_v2 0 failed; Aurora unchanged); the accepted files were only read, never committed (the data lane does not edit the addon repo). Every line was rerun locally with the same `pack_check` flags as `tools/regression.sh` (frozen prices, quick) on the night base pack and the final pack; the local numbers match the runner's on every line.

Columns: before = addon baselines (data `main`), after = this branch. "Sheets bought" = recipe sheets the after plan buys that the before plan does not. "Smooth plan" = the LP's play hours before and after (the line `hours X (LP Y)`): when it does not move, the change comes from rounding the plan to whole runs (the known effect N4b: a change to an offer moves rounded plans), not from a cost.

| Legendary | Strategy | Before | After | Sheets bought | Smooth plan (h) |
|---|---|---|---|---|---|
| Aurene's Gaze | Balanced | 10 d, 39 h, 812 g | 12 d, 43 h, 811 g | none bought | 36.1 to 36.1 |
| Aurene's Gaze | Fastest | 10 d, 39 h, 812 g | 12 d, 43 h, 811 g | none bought | 36.1 to 36.1 |
| Aurene's Wing | Balanced | 10 d, 40 h, 806 g | 12 d, 43 h, 805 g | none bought | 36.0 to 36.0 |
| Aurene's Wing | Fastest | 10 d, 40 h, 806 g | 12 d, 43 h, 805 g | none bought | 36.0 to 36.0 |
| The Binding of Ipos | Cheapest | 85 d, 338 h, 168 g | 84 d, 335 h, 182 g | Recipe: Ars Goetia, Recipe: Mark of the Unnamed | 332.0 to 332.0 |
| The Shining Blade | Fastest | 13 d, 52 h, 1382 g | 14 d, 55 h, 1389 g | Recipe: Exemplar's Edge, Recipe: Save the Queen | 47.3 to 47.0 |
| The Shining Blade | Balanced | 13 d, 52 h, 1383 g | 14 d, 55 h, 1389 g | Recipe: Exemplar's Edge, Recipe: Save the Queen | 47.3 to 47.0 |
| Aurene's Insight | Balanced | 10 d, 39 h, 799 g | 11 d, 44 h, 796 g | none bought | 35.9 to 35.4 |
| Aurene's Insight | Fastest | 10 d, 39 h, 799 g | 11 d, 44 h, 796 g | none bought | 35.9 to 35.4 |
| Aurene's Wisdom | Balanced | 10 d, 39 h, 799 g | 11 d, 44 h, 802 g | none bought | 36.0 to 35.6 |
| Aurene's Wisdom | Fastest | 10 d, 39 h, 799 g | 11 d, 44 h, 802 g | none bought | 36.0 to 35.6 |
| Aurene's Flight | Balanced | 10 d, 39 h, 811 g | 11 d, 44 h, 810 g | none bought | 36.1 to 35.7 |
| Aurene's Flight | Fastest | 10 d, 39 h, 811 g | 11 d, 44 h, 810 g | none bought | 36.1 to 35.7 |
| Exordium | Balanced | 13 d, 52 h, 1393 g | 14 d, 55 h, 1396 g | Recipe: Exitare, Recipe: Malumres | 47.9 to 48.2 |
| Exordium | Fastest | 13 d, 52 h, 1393 g | 14 d, 55 h, 1396 g | Recipe: Exitare, Recipe: Malumres | 47.9 to 48.2 |
| Legendary Rune | Cheapest | 13 d, 52 h, 65 g | 14 d, 55 h, 62 g | Recipe: Mystic Aspect | 52.0 to 52.0 |
| Rodgort | Balanced | 8 d, 31 h, 760 g | 9 d, 32 h, 755 g | Recipe: Liquid Flame | 29.9 to 30.1 |
| Rodgort | Fastest | 8 d, 31 h, 760 g | 9 d, 32 h, 755 g | Recipe: Liquid Flame | 29.9 to 30.1 |
| Shooshadoo | Cheapest | 80 d, 317 h, 182 g | 79 d, 315 h, 186 g | Recipe: Friendship, Recipe: Trust | 312.0 to 312.0 |
| Aurene's Voice | Balanced | 11 d, 41 h, 802 g | 12 d, 45 h, 803 g | none bought | 36.1 to 36.1 |
| Aurene's Voice | Fastest | 11 d, 41 h, 802 g | 12 d, 45 h, 803 g | none bought | 36.1 to 36.1 |
| Flames of War | Cheapest | 80 d, 316 h, 207 g | 79 d, 316 h, 207 g | Recipe: Forgotten Brilliance, Recipe: Liturgy | 312.0 to 312.0 |
| Ad Infinitum | Balanced | 13 d, 42 h, 671 g | 13 d, 43 h, 646 g | Recipe: Finite Result, Recipe: Unbound, Recipe: Upper Bound | 39.1 to 39.1 |
| Ad Infinitum | Fastest | 13 d, 42 h, 671 g | 13 d, 43 h, 646 g | Recipe: Finite Result, Recipe: Unbound, Recipe: Upper Bound | 39.1 to 39.1 |
| Obsidian Heavy Cuisses | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Heavy Gauntlets | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Heavy Greaves | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Light Gloves | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Light Pants | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Light Shoes | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Medium Boots | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Medium Gloves | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Medium Leggings | Fastest | 7 d, 25 h, 265 g | 7 d, 23 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Howler | Balanced | 8 d, 31 h, 708 g | 8 d, 31 h, 733 g | Recipe: Wolf Statue | 29.4 to 29.5 |
| Howler | Fastest | 8 d, 31 h, 708 g | 8 d, 31 h, 733 g | Recipe: Wolf Statue | 29.4 to 29.5 |
| Obsidian Heavy Cuisses | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Heavy Gauntlets | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Heavy Greaves | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Light Gloves | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Light Pants | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Light Shoes | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Medium Boots | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Medium Gloves | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| Obsidian Medium Leggings | Balanced | 7 d, 25 h, 265 g | 7 d, 24 h, 241 g | Recipe: Legendary Obsidian Armor | 18.2 to 17.9 |
| The Minstrel | Balanced | 8 d, 31 h, 696 g | 8 d, 31 h, 721 g | Recipe: Gift of Music | 29.4 to 29.5 |
| The Minstrel | Fastest | 8 d, 31 h, 696 g | 8 d, 31 h, 721 g | Recipe: Gift of Music | 29.4 to 29.5 |
| The Predator | Balanced | 8 d, 31 h, 703 g | 8 d, 31 h, 728 g | Recipe: Gift of Stealth | 29.5 to 29.6 |
| The Predator | Fastest | 8 d, 31 h, 703 g | 8 d, 31 h, 728 g | Recipe: Gift of Stealth | 29.5 to 29.6 |
| Orrax Manifested | Fastest | 19 d, 73 h, 1686 g | 19 d, 73 h, 1708 g | Recipe: Gift of Darkness | 67.1 to 67.7 |
| Orrax Manifested | Balanced | 19 d, 73 h, 1687 g | 19 d, 73 h, 1708 g | Recipe: Gift of Darkness | 67.0 to 67.7 |
| Obsidian Heavy Breastplate | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Heavy Breastplate | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Heavy Helmet | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Heavy Helmet | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Heavy Pauldrons | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Heavy Pauldrons | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Light Crown | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Light Crown | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Light Mantle | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Light Mantle | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Light Regalia | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Light Regalia | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Medium Jacket | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Medium Jacket | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Medium Mask | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Medium Mask | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Medium Shoulders | Balanced | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Obsidian Medium Shoulders | Fastest | 7 d, 25 h, 285 g | 7 d, 25 h, 269 g | Recipe: Legendary Obsidian Armor | 18.3 to 18.3 |
| Shooshadoo | Balanced | 14 d, 53 h, 1366 g | 14 d, 52 h, 1380 g | Recipe: Friendship, Recipe: Trust | 46.7 to 47.1 |
| Frostfang | Cheapest | 32 d, 125 h, 210 g | 32 d, 127 h, 221 g | none bought | 124.0 to 124.0 |
| Kudzu | Cheapest | 35 d, 137 h, 275 g | 35 d, 138 h, 286 g | Recipe: Gift of Nature | 136.0 to 136.0 |
| Eureka | Cheapest | 80 d, 320 h, 198 g | 80 d, 318 h, 207 g | Recipe: Endeavor, Recipe: Hypothesis | 312.0 to 312.0 |
| Twilight | Balanced | 9 d, 35 h, 799 g | 9 d, 36 h, 809 g | Recipe: Gift of Darkness | 31.4 to 31.6 |
| Twilight | Fastest | 9 d, 35 h, 799 g | 9 d, 36 h, 809 g | Recipe: Gift of Darkness | 31.4 to 31.6 |
| Aurene's Insight | Cheapest | 62 d, 139 h, 206 g | 62 d, 138 h, 197 g | Sheaf of Recipes: Dragon's Insight | 129.6 to 128.9 |
| Claw of the Khan-Ur | Cheapest | 80 d, 319 h, 205 g | 80 d, 317 h, 197 g | Recipe: Claw of Execution, Recipe: Claw of Resolution | 312.0 to 312.0 |
| Endless Summer | Fastest | 15 d, 60 h, 1213 g | 15 d, 60 h, 1223 g | Recipe: Gift of Light | 57.6 to 57.8 |
| Frenzy | Balanced | 8 d, 31 h, 700 g | 8 d, 31 h, 710 g | Recipe: Gift of Water | 29.3 to 29.4 |
| Frenzy | Cheapest | 31 d, 123 h, 222 g | 31 d, 123 h, 232 g | Recipe: Gift of Water | 120.0 to 120.0 |
| Frenzy | Fastest | 8 d, 31 h, 700 g | 8 d, 31 h, 710 g | Recipe: Gift of Water | 29.3 to 29.4 |
| Howler | Cheapest | 40 d, 159 h, 235 g | 40 d, 159 h, 245 g | Recipe: Wolf Statue | 156.0 to 156.0 |
| Incinerator | Cheapest | 39 d, 156 h, 239 g | 39 d, 156 h, 249 g | Recipe: Liquid Flame | 152.0 to 152.0 |
| Kamohoali'i Kotaki | Cheapest | 31 d, 121 h, 294 g | 31 d, 121 h, 304 g | Recipe: Shark Statue | 116.0 to 116.0 |
| Kraitkin | Balanced | 9 d, 32 h, 753 g | 9 d, 33 h, 762 g | Recipe: Eel Statue | 30.2 to 30.3 |
| Kraitkin | Cheapest | 32 d, 127 h, 266 g | 32 d, 127 h, 276 g | Recipe: Eel Statue | 124.0 to 124.0 |
| Kraitkin | Fastest | 9 d, 32 h, 753 g | 9 d, 33 h, 762 g | Recipe: Eel Statue | 30.2 to 30.3 |
| Meteorlogicus | Balanced | 9 d, 32 h, 768 g | 9 d, 32 h, 778 g | Recipe: Gift of Weather | 30.5 to 30.7 |
| Meteorlogicus | Cheapest | 37 d, 146 h, 250 g | 37 d, 146 h, 260 g | Recipe: Gift of Weather | 140.0 to 140.0 |
| Meteorlogicus | Fastest | 9 d, 32 h, 768 g | 9 d, 32 h, 778 g | Recipe: Gift of Weather | 30.5 to 30.7 |
| Orrax Manifested | Cheapest | 64 d, 255 h, 959 g | 64 d, 255 h, 969 g | Recipe: Gift of Darkness | 248.0 to 248.0 |
| Quip | Balanced | 9 d, 33 h, 792 g | 9 d, 33 h, 802 g | Recipe: Gift of Entertainment | 30.9 to 31.1 |
| Quip | Cheapest | 32 d, 127 h, 358 g | 32 d, 127 h, 368 g | Recipe: Gift of Entertainment | 124.0 to 124.0 |
| Quip | Fastest | 9 d, 33 h, 792 g | 9 d, 33 h, 802 g | Recipe: Gift of Entertainment | 30.9 to 31.1 |
| Rodgort | Cheapest | 36 d, 142 h, 235 g | 36 d, 142 h, 245 g | Recipe: Liquid Flame | 140.0 to 140.0 |
| Shooshadoo | Fastest | 14 d, 53 h, 1366 g | 14 d, 51 h, 1374 g | Recipe: Friendship, Recipe: Trust | 46.7 to 46.4 |
| Sunrise | Cheapest | 36 d, 140 h, 224 g | 36 d, 140 h, 234 g | Recipe: Gift of Light | 136.0 to 136.0 |
| The Bifrost | Balanced | 8 d, 32 h, 722 g | 8 d, 32 h, 732 g | Recipe: Gift of Color | 29.8 to 29.9 |
| The Bifrost | Cheapest | 38 d, 151 h, 245 g | 38 d, 151 h, 255 g | Recipe: Gift of Color | 148.0 to 148.0 |
| The Bifrost | Fastest | 8 d, 32 h, 722 g | 8 d, 32 h, 732 g | Recipe: Gift of Color | 29.8 to 29.9 |
| The Dreamer | Balanced | 8 d, 30 h, 662 g | 8 d, 30 h, 672 g | Recipe: Unicorn Statue | 29.0 to 29.1 |
| The Dreamer | Fastest | 8 d, 30 h, 662 g | 8 d, 30 h, 672 g | Recipe: Unicorn Statue | 29.0 to 29.1 |
| The Flameseeker Prophecies | Cheapest | 35 d, 139 h, 244 g | 35 d, 139 h, 254 g | Recipe: Gift of History | 136.0 to 136.0 |
| The Juggernaut | Balanced | 9 d, 33 h, 719 g | 9 d, 33 h, 729 g | Recipe: Vial of Quicksilver | 29.6 to 29.8 |
| The Juggernaut | Cheapest | 38 d, 149 h, 273 g | 38 d, 149 h, 283 g | Recipe: Vial of Quicksilver | 144.0 to 144.0 |
| The Juggernaut | Fastest | 9 d, 33 h, 719 g | 9 d, 33 h, 729 g | Recipe: Vial of Quicksilver | 29.6 to 29.8 |
| The Minstrel | Cheapest | 33 d, 128 h, 231 g | 33 d, 128 h, 241 g | Recipe: Gift of Music | 124.0 to 124.0 |
| The Moot | Balanced | 9 d, 34 h, 776 g | 9 d, 34 h, 786 g | Recipe: Gift of Entertainment | 30.6 to 30.8 |
| The Moot | Cheapest | 33 d, 130 h, 352 g | 33 d, 130 h, 362 g | Recipe: Gift of Entertainment | 124.0 to 124.0 |
| The Moot | Fastest | 9 d, 34 h, 776 g | 9 d, 34 h, 786 g | Recipe: Gift of Entertainment | 30.6 to 30.8 |
| The Predator | Cheapest | 39 d, 155 h, 222 g | 39 d, 155 h, 232 g | Recipe: Gift of Stealth | 152.0 to 152.0 |
| Verdarach | Balanced | 13 d, 52 h, 1367 g | 13 d, 51 h, 1376 g | Recipe: Call of the Void, Recipe: Hifthorn | 47.0 to 47.3 |
| Endless Summer | Balanced | 15 d, 60 h, 1213 g | 15 d, 60 h, 1222 g | Recipe: Gift of Light | 57.6 to 57.6 |
| Eureka | Balanced | 14 d, 53 h, 1379 g | 14 d, 55 h, 1386 g | Recipe: Endeavor, Recipe: Hypothesis | 47.3 to 46.9 |
| Flames of War | Balanced | 13 d, 52 h, 1367 g | 13 d, 51 h, 1375 g | Recipe: Forgotten Brilliance, Recipe: Liturgy | 47.0 to 47.3 |
| Incinerator | Balanced | 9 d, 34 h, 767 g | 9 d, 34 h, 776 g | Recipe: Liquid Flame | 30.4 to 30.7 |
| Incinerator | Fastest | 9 d, 34 h, 767 g | 9 d, 34 h, 776 g | Recipe: Liquid Flame | 30.4 to 30.7 |
| Pharus | Cheapest | 79 d, 316 h, 231 g | 79 d, 316 h, 240 g | Recipe: Exitus, Recipe: Spero | 312.0 to 312.0 |
| Twilight | Cheapest | 33 d, 132 h, 216 g | 33 d, 129 h, 222 g | Recipe: Gift of Darkness | 128.0 to 128.0 |
| Verdarach | Fastest | 13 d, 52 h, 1367 g | 13 d, 51 h, 1375 g | Recipe: Call of the Void, Recipe: Hifthorn | 47.0 to 47.3 |
| Aurene's Gaze | Cheapest | 62 d, 139 h, 205 g | 62 d, 140 h, 198 g | Sheaf of Recipes: Dragon's Gaze | 128.7 to 130.0 |
| Aurene's Wisdom | Cheapest | 62 d, 139 h, 205 g | 62 d, 140 h, 198 g | Sheaf of Recipes: Dragon's Wisdom | 128.7 to 130.0 |
| Sunrise | Balanced | 9 d, 33 h, 762 g | 9 d, 35 h, 768 g | Recipe: Gift of Light | 30.3 to 30.5 |
| Sunrise | Fastest | 9 d, 33 h, 762 g | 9 d, 35 h, 768 g | Recipe: Gift of Light | 30.3 to 30.5 |
| The Dreamer | Cheapest | 30 d, 118 h, 242 g | 30 d, 119 h, 249 g | Recipe: Paintbrush, Recipe: Unicorn Statue | 116.0 to 116.0 |
| Eureka | Fastest | 14 d, 54 h, 1378 g | 14 d, 55 h, 1384 g | Recipe: Endeavor, Recipe: Hypothesis | 47.3 to 47.6 |
| Flames of War | Fastest | 13 d, 51 h, 1368 g | 13 d, 51 h, 1375 g | Recipe: Forgotten Brilliance, Recipe: Liturgy | 47.0 to 47.3 |
| The Flameseeker Prophecies | Balanced | 9 d, 33 h, 724 g | 9 d, 33 h, 717 g | Recipe: Gift of History | 29.5 to 29.8 |
| The Flameseeker Prophecies | Fastest | 9 d, 33 h, 724 g | 9 d, 33 h, 717 g | Recipe: Gift of History | 29.5 to 29.8 |
| The HMS Divinity | Balanced | 14 d, 55 h, 1397 g | 14 d, 55 h, 1404 g | Recipe: Man o' War, Recipe: Schooner | 48.2 to 48.5 |
| The HMS Divinity | Fastest | 14 d, 55 h, 1397 g | 14 d, 55 h, 1404 g | Recipe: Man o' War, Recipe: Schooner | 48.2 to 48.5 |
| Claw of the Khan-Ur | Balanced | 14 d, 55 h, 1378 g | 14 d, 55 h, 1384 g | Recipe: Claw of Execution, Recipe: Claw of Resolution | 47.3 to 47.6 |
| Claw of the Khan-Ur | Fastest | 14 d, 55 h, 1378 g | 14 d, 55 h, 1384 g | Recipe: Claw of Execution, Recipe: Claw of Resolution | 47.3 to 47.6 |
| Kudzu | Balanced | 8 d, 30 h, 704 g | 8 d, 30 h, 698 g | Recipe: Gift of Nature | 29.0 to 29.2 |
| Kudzu | Fastest | 8 d, 30 h, 704 g | 8 d, 30 h, 698 g | Recipe: Gift of Nature | 29.0 to 29.2 |
| The Binding of Ipos | Fastest | 14 d, 54 h, 1406 g | 14 d, 54 h, 1412 g | Recipe: Ars Goetia, Recipe: Mark of the Unnamed | 48.3 to 48.6 |
| Endless Summer | Cheapest | 37 d, 147 h, 799 g | 37 d, 147 h, 804 g | Recipe: Gift of Light | 144.0 to 144.0 |
| Pharus | Balanced | 14 d, 55 h, 1400 g | 14 d, 55 h, 1405 g | Recipe: Exitus, Recipe: Spero | 48.2 to 48.5 |
| Pharus | Fastest | 14 d, 56 h, 1401 g | 14 d, 55 h, 1405 g | Recipe: Exitus, Recipe: Spero | 48.2 to 48.5 |
| Sharur | Fastest | 14 d, 54 h, 1390 g | 14 d, 53 h, 1394 g | Recipe: Might of Arah, Recipe: Vizier's Folly | 47.8 to 48.1 |
| The Binding of Ipos | Balanced | 14 d, 54 h, 1406 g | 14 d, 52 h, 1409 g | Recipe: Ars Goetia, Recipe: Mark of the Unnamed | 48.3 to 47.9 |
| Verdarach | Cheapest | 79 d, 316 h, 199 g | 79 d, 315 h, 195 g | Recipe: Call of the Void, Recipe: Hifthorn | 312.0 to 312.0 |
| Kamohoali'i Kotaki | Balanced | 9 d, 33 h, 768 g | 9 d, 33 h, 772 g | Recipe: Shark Statue | 30.3 to 30.5 |
| Kamohoali'i Kotaki | Fastest | 9 d, 33 h, 768 g | 9 d, 33 h, 772 g | Recipe: Shark Statue | 30.3 to 30.5 |
| Legendary Sigil | Balanced | 6 d, 10 h, 271 g | 6 d, 9 h, 274 g | Recipe: Mystic Mote | 7.8 to 7.8 |
| Legendary Sigil | Fastest | 6 d, 10 h, 271 g | 6 d, 9 h, 274 g | Recipe: Mystic Mote | 7.8 to 7.8 |
| Obsidian Heavy Breastplate | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Heavy Helmet | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Heavy Pauldrons | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Light Crown | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Light Mantle | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Light Regalia | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Medium Jacket | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Medium Mask | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Obsidian Medium Shoulders | Cheapest | 12 d, 46 h, 123 g | 12 d, 47 h, 126 g | Recipe: Legendary Obsidian Armor | 40.0 to 40.0 |
| Sharur | Balanced | 14 d, 54 h, 1390 g | 14 d, 53 h, 1393 g | Recipe: Might of Arah, Recipe: Vizier's Folly | 47.8 to 48.1 |
| Sharur | Cheapest | 80 d, 316 h, 216 g | 80 d, 319 h, 217 g | Recipe: Might of Arah, Recipe: Vizier's Folly | 312.0 to 312.0 |
| Exordium | Cheapest | 80 d, 319 h, 212 g | 80 d, 317 h, 213 g | Recipe: Exitare, Recipe: Malumres | 312.0 to 312.0 |
| The Shining Blade | Cheapest | 80 d, 320 h, 197 g | 80 d, 317 h, 197 g | Recipe: Exemplar's Edge, Recipe: Save the Queen | 312.0 to 312.0 |
| Ad Infinitum | Cheapest | 38 d, 129 h, 181 g | 38 d, 130 h, 180 g | Recipe: Finite Result, Recipe: Unbound, Recipe: Upper Bound | 124.0 to 124.0 |
| Aurene's Flight | Cheapest | 62 d, 138 h, 207 g | 62 d, 139 h, 206 g | Sheaf of Recipes: Dragon's Flight | 128.8 to 130.1 |
| Aurene's Persuasion | Cheapest | 62 d, 138 h, 205 g | 62 d, 138 h, 207 g | Sheaf of Recipes: Dragon's Persuasion | 128.5 to 128.5 |
| Aurene's Voice | Cheapest | 62 d, 132 h, 204 g | 62 d, 132 h, 206 g | Sheaf of Recipes: Dragon's Horn | 123.6 to 123.6 |
| Aurene's Wing | Cheapest | 62 d, 138 h, 207 g | 62 d, 139 h, 206 g | Sheaf of Recipes: Dragon's Wing | 128.8 to 130.1 |
| Xiuquatl | Balanced | 14 d, 53 h, 1417 g | 14 d, 55 h, 1417 g | Recipe: Obelisk, Recipe: Tlehco | 48.8 to 49.2 |
| Xiuquatl | Cheapest | 84 d, 334 h, 193 g | 84 d, 335 h, 192 g | Recipe: Obelisk, Recipe: Tlehco | 332.0 to 332.0 |
| Xiuquatl | Fastest | 14 d, 53 h, 1417 g | 14 d, 55 h, 1417 g | Recipe: Obelisk, Recipe: Tlehco | 48.8 to 49.2 |
| Aurene's Argument | Balanced | 10 d, 40 h, 816 g | 10 d, 40 h, 815 g | none bought | 36.3 to 36.3 |
| Aurene's Argument | Cheapest | 62 d, 136 h, 207 g | 62 d, 136 h, 208 g | Sheaf of Recipes: Dragon's Argument | 128.4 to 128.4 |
| Aurene's Argument | Fastest | 10 d, 40 h, 816 g | 10 d, 40 h, 815 g | none bought | 36.3 to 36.3 |
| Aurene's Bite | Cheapest | 62 d, 130 h, 205 g | 62 d, 130 h, 206 g | Sheaf of Recipes: Dragon's Bite | 123.9 to 123.9 |
| Aurene's Breath | Cheapest | 62 d, 135 h, 207 g | 62 d, 135 h, 208 g | Sheaf of Recipes: Dragon's Breath | 128.0 to 128.0 |
| Aurene's Claw | Cheapest | 62 d, 130 h, 205 g | 62 d, 131 h, 205 g | Sheaf of Recipes: Dragon's Claw | 123.8 to 123.8 |
| Aurene's Fang | Cheapest | 62 d, 130 h, 205 g | 62 d, 130 h, 206 g | Sheaf of Recipes: Dragon's Fang | 123.9 to 123.9 |
| Aurene's Rending | Balanced | 11 d, 41 h, 805 g | 11 d, 41 h, 806 g | none bought | 36.1 to 36.1 |
| Aurene's Rending | Cheapest | 62 d, 136 h, 207 g | 62 d, 136 h, 208 g | Sheaf of Recipes: Dragon's Rending | 128.4 to 128.4 |
| Aurene's Rending | Fastest | 11 d, 41 h, 805 g | 11 d, 41 h, 806 g | none bought | 36.1 to 36.1 |
| Aurene's Scale | Cheapest | 62 d, 130 h, 204 g | 62 d, 130 h, 205 g | Sheaf of Recipes: Dragon's Scale | 123.5 to 123.5 |
| Aurene's Tail | Cheapest | 62 d, 136 h, 207 g | 62 d, 136 h, 208 g | Sheaf of Recipes: Dragon's Tail | 128.4 to 128.4 |
| Aurene's Weight | Cheapest | 62 d, 136 h, 207 g | 62 d, 136 h, 208 g | Sheaf of Recipes: Dragon's Weight | 128.4 to 128.4 |
| Aurene's Weight | Fastest | 10 d, 40 h, 815 g | 10 d, 40 h, 816 g | none bought | 36.3 to 36.3 |
| Legendary Sigil | Cheapest | 14 d, 55 h, 87 g | 14 d, 55 h, 88 g | Recipe: Mystic Mote | 52.0 to 52.0 |
| Obsidian (Heavy) full set | Cheapest | 75 d, 297 h, 623 g | 75 d, 297 h, 624 g | Recipe: Legendary Obsidian Armor | (set run: 623 to 624 g Cheapest, 1606 to 1607 g Fastest, local pack_check) |
| Obsidian (Heavy) full set | Fastest | 41 d, 117 h, 1606 g | 41 d, 117 h, 1607 g | Recipe: Legendary Obsidian Armor | (set run: 623 to 624 g Cheapest, 1606 to 1607 g Fastest, local pack_check) |
| Obsidian (Light) full set | Cheapest | 75 d, 297 h, 623 g | 75 d, 297 h, 624 g | Recipe: Legendary Obsidian Armor | (set run: 623 to 624 g Cheapest, 1606 to 1607 g Fastest, local pack_check) |
| Obsidian (Light) full set | Fastest | 41 d, 117 h, 1606 g | 41 d, 117 h, 1607 g | Recipe: Legendary Obsidian Armor | (set run: 623 to 624 g Cheapest, 1606 to 1607 g Fastest, local pack_check) |
| Obsidian (Medium) full set | Cheapest | 75 d, 297 h, 623 g | 75 d, 297 h, 624 g | Recipe: Legendary Obsidian Armor | (set run: 623 to 624 g Cheapest, 1606 to 1607 g Fastest, local pack_check) |
| Obsidian (Medium) full set | Fastest | 41 d, 117 h, 1606 g | 41 d, 117 h, 1607 g | Recipe: Legendary Obsidian Armor | (set run: 623 to 624 g Cheapest, 1606 to 1607 g Fastest, local pack_check) |
