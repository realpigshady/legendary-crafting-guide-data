# Data repo rules

- Public repo: wiki and official-API data, plus the project dataset that started from the [fast] Farming Community data (public use allowed by Fast Farming 2026-12-01; keep the "Credits" section in `README.md`). gw2.app data lives only on `gw2app-*` branches and never ships.
- The wiki is reachable only from GitHub Actions; investigate with the probe job (`probe/queries.json`), never by scraping. 1 s per page, 2 s per SMW ask; on 403/429/5xx retry each request up to 10 times within about a minute, and a probe job stopped by refused requests may be run again at once (owner 2026-11-12, kept 2026-12-13), no hours-long stop; a few builds a day at most; use `[skip ci]` on commits that don't need a build.
- `snapshot/` holds every answer; CI rebuilds offline and fails if the pack differs. Keep it green.
- Builds are dry runs unless published by hand (`publish` input) or `AUTO_PUBLISH=true`.
- Start every session with the addon repo's `docs/HANDOFF.md` (claude.ai project `claude/HANDOFF.md`) and the Data chat brief (`claude/chats/data.md`). Update HANDOFF before ending.
