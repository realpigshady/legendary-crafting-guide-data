# Legendary Crafting Guide — data pack

Public, auto-generated game data for the Legendary Crafting Guide Nexus addon: Mystic Forge recipes, collection steps, guidance text, wiki links, nearest waypoints and (later) activity yields — the parts the official GW2 API does not expose.

Nothing here is hand-maintained. A weekly GitHub Action rebuilds the pack and publishes it:

- `releases/latest` → `pack.json`, `pack.json.sha256` (what the addon downloads)
- `releases/pack-YYYYMMDD-HHMM` → dated history
- An issue is opened when new legendary item IDs appear in `/v2/legendaryarmory`.

## Sources and manners

- Official GW2 API (`api.guildwars2.com`), no key.
- GW2 wiki through the **MediaWiki API** only (`api.php`), never rendered HTML. One request per second, cached between runs, identifying User-Agent.
- Wiki content is © its contributors under the wiki's license; GW2 data © ArenaNet. Fan project, not affiliated with ArenaNet.

## When the wiki or API is down

Every successful response is committed under `snapshot/`. During an outage the builder uses those snapshots (any age), marks the pack with `stale_sources`, and a daily retry rebuilds once sources are back. If a needed page has never been fetched, the build aborts and `latest` stays as it was.

## Lookup cache (ad-hoc questions)

`lookup/` keeps wiki and official-API answers to ad-hoc questions, one file per answer with its request and fetch date (UTC), indexed in `lookup/index.json`. Only wiki and API answers go here, never the project dataset. `tools/lookup.py` answers from it locally:

```bash
python3 tools/lookup.py page "Gift of Battle"
python3 tools/lookup.py ask "[[Sells item::Mystic Clover]]|?Has vendor|limit=50"
python3 tools/lookup.py api /v2/items 19675 19976
python3 tools/lookup.py --fetch batch questions.json   # misses and entries older than 7 days: one probe job
```

With `--fetch`, every miss and every entry older than 7 days goes to one `probe-wiki.yml` run (`mode=lookup`), which commits the answers to the current branch; the tool then pulls and answers. `probe-wiki.yml` also keeps its `probe/queries.json` replies in the cache, and its weekly schedule (Tuesday 03:41 UTC, `mode=refresh`) re-fetches every entry older than 7 days. Trading Post prices and listings count as fresh for 1 hour only. The pack build keeps using `snapshot/`.

## Local run

```bash
pip install pytest
pytest -q tests
python tools/build_pack.py --out dist --limit 3
```

## Layout

```
docs/WIKI_DATA_INVENTORY.md  what is cached from the wiki and how big it gets
config/families.json   legendary families → wiki category (only gen2_weapon enabled)
schema/pack.schema.json pack format v1
tools/build_pack.py    generator (API side, output)
tools/wiki_pack.py     wiki side: revision-aware page store (50 titles/request, only changed
                       pages downloaded, stored under snapshot/wiki-pages/), recipe-tree walk;
                       wiki template names live in its TEMPLATES table
tools/unlock_sources.py + config/unlock_sources.json
                       unlock facts the walk misses: an item had by opening a box an
                       achievement gives (Ad Infinitum's Solutions), a vendor opened by an
                       achievement and a weekly hand-in (Myung-Hee, The Jade Vault), an
                       instance resolved as its entrance for waypoints (Mistlock Observatory)
tools/research_note_gear.py + config/research_note_gear.json
                       Research Note gear: crafted armor and weapons ranked by cost per note
                       from the official API (lowest listing, notes by a rarity/level/type
                       rule), the 20 cheapest in the pack as research_note_gear, each with
                       its sell listing depth (/v2/commerce/listings, [price, units] up to
                       2 times the ranked price); the inputs of the cheapest 200 and the
                       listed items' depth kept in snapshot/research-note-gear.json
tools/daily_crafts.py + config/daily_crafts.json
                       items crafted once a day per account (API /v2/dailycrafting):
                       max_crafts_per_day on their craft sources, shared by an item's recipes
tests/                 parser tests (offline)
```

> First CI run: verify the `wiki_category` names in `config/families.json`. The build fails loudly if a family matches zero legendaries.

## Credits

Activity loot, yields, run times and conversions used by the Legendary Crafting Guide started from the **[fast] Farming Community** dataset ([fast.farming-community.eu](https://fast.farming-community.eu)), Thank you to the Fast Farming Community.
