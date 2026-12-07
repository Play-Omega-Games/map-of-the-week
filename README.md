# 🗺️ Map of the Week

Part of the Omega Home Library, Story Shelf (ages 7 to 12), by Omega Games. A Grok Bot template that brings a family one real historic map a week from the Library of Congress, with a find-it game, a then-and-now note and a map-skills question.

## What the bot loads
- `plans/maps.json`: the 24-map plan. Raw URL: https://raw.githubusercontent.com/Play-Omega-Games/map-of-the-week/main/plans/maps.json

## The plan
- 24 maps, 8 per theme: US history, world exploration and cities, from 1507 to 1903, in a mixed rotation.
- Each map: title, year, maker, a short intro, the Library of Congress item link and IIIF image link, the rights statement from the item record, five find-its with hints (Quick uses the first three), a Challenge for ages 10 to 12, a then-and-now note with its source link, and a map-skills question with three choices, the answer and why.
- `meta`: themes, length modes, the sources line, the Next shelf picks and the contact line.

## Sources and rights
- Every map is from the Library of Congress (Geography and Map Division and World Digital Library collections), made before 1931, with no Rights Advisory on its item record and a rights statement that reads free to use and reuse, public domain, or no known restrictions. The statement for each map is stored with it in the plan.
- Then-and-now notes are checked against their linked source pages (NPS, LoC, UNESCO, EPA, NSF, USGS, NSIDC, city and state sites).
- Find-its, hints, questions and notes are original to Omega Games.

## Build and check
```
python3 scripts/loc.py <words>         # search LoC maps (slow; retries built in)
python3 scripts/build_plan.py          # data/items/*.json -> plans/maps.json
python3 tests/test_plan.py             # plan checks (24 maps, 8 per theme, rights, fields, no em dashes)
python3 scripts/check_links.py         # live: each record still free to use with no Rights Advisory, each image loads, each source still says what the note says
python3 scripts/check_links.py --raw   # after the repo is pushed: the raw plan equals the local file
```

## License
Plan text: CC0 1.0. Code: MIT. Map images: see each map's Library of Congress rights statement. See LICENSE.

Questions or ideas? Contact Omega Games at john@playomega.games.
