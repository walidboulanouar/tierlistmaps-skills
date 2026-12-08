---
name: csv-country-map
description: "Turn a CSV or table with a country (or US state) column and a number column into a colored map (choropleth) with a legend on tierlistmaps.com, then give an edit link and a PNG. Use when someone pastes data by country or state, or says \"map this CSV\", \"make a choropleth\", \"color the countries by\", \"heat map of countries\" or \"map of US states by\"."
---

# Map of countries from a CSV

Paste a CSV with a country column and a number: get a colored map with a legend.

Example prompt: "Map this CSV of population density in Europe: <pasted rows>."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Read the data. Find the place column (country names or ISO codes, or US states, German states, French regions...) and the value column. If several numbers, ask which one, or pick the one in the title.
2. Pick the region: `europe`, `world`, `africa`, `asia`, `namerica`, `samerica`, `oceania`, `mena`, or a country code (`us`, `de`, `fr`, `gb`, `in`, `br`...) for its states or regions.
3. Turn values into levels 0 to 4 by quantiles (the top fifth is 4). Keep the exact numbers for the notes.
4. `create_map` with `mode: "geo"`, `region`, a title that says what is colored ("Coffee per person in Europe"), `subtitle` with the source and year, and `legend: {label, lo, hi}` with the real range ("kg per person", "2 kg", "12 kg").
5. Color the map: `set_levels({mapId, token, levels: {"FI": 4, "DE": 3, ...}})`. With the REST API it is `PUT /api/v1/maps/<id>/levels` with `{"levels": {...}, "legend": {...}}`.
6. Add 3 to 6 note cards for the extremes: `add_items` with `{country: "FI", title: "Finland", body: "12 kg a person, the most in the world"}`. Notes color their country at full strength, so set `level` on each note to its real level.
7. For categories instead of numbers ("drives on the left", "uses the euro"), use `steps` with your own labels and give each place a step label as its level.

## Checks before you finish

- **Pictures:** the `add_items` answer gives each item's `logo`: an image path, or `letter` / `none` when no picture was found. For a brand, retry those items with `update_items` and the company's main domain (`openai.com`, not `chat.openai.com`) or an `imageUrl`; for anything else try another `imageQuery`. If nothing works, a clean text tile is fine.
- **Short text on tier lists:** the PNG shows about 12 characters of each tile label and 5 of each tier name. Keep labels short (put the detail in `sub`) and keep tier names short ("Huge", "Big", "Okay", "Meh", "Gone"); say what the tiers mean in the `subtitle`.
- **Facts:** every name, number and claim on the map must come from the person, the page or a source you read. Leave out what you could not check.

## Finish

1. With MCP, call `show_map({mapId, token})` once, when the map is filled in (clients with cards draw it in the chat).
2. Reply with:
   - **Edit link:** the `editUrl`. The person can drag anything, click any text to edit it, and download the PNG.
   - **PNG:** `https://tierlistmaps.com/m/<mapId>?download=png` (opens the map and downloads the PNG). If you can run Python with Playwright and Chrome installed, this saves the file: `curl -fsSL https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/scripts/png.py -o png.py && python3 png.py <mapId> <name>.png`.
3. Say in one line that the map is kept 7 days after its last edit, so they should download the PNG to keep it.

## REST fallback

No key. Every write sends the token as `Authorization: Bearer <editToken>`.

```bash
# create: the answer has mapId, editToken, editUrl
curl -s https://tierlistmaps.com/api/v1/maps -H 'content-type: application/json' \
  -d '{"title":"My map","mode":"tier"}'
# add items (up to 150 a call): the same item fields as add_items
curl -s https://tierlistmaps.com/api/v1/maps/$ID/items -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' \
  -d '{"items":[{"label":"Linear","domain":"linear.app","tier":"S"}]}'
# change the map itself (title, subtitle, axes, tiers...)
curl -s -X PATCH https://tierlistmaps.com/api/v1/maps/$ID -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' -d '{"subtitle":"..."}'
# geo maps: color countries 0 to 4
curl -s -X PUT https://tierlistmaps.com/api/v1/maps/$ID/levels -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' -d '{"levels":{"FR":4}}'
```

Full reference: https://tierlistmaps.com/developers (OpenAPI at https://tierlistmaps.com/api/openapi.json). Limits: 150 items a call, 300 a map, 300 calls an hour.

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/csv-country-map.png
