---
name: spreadsheet-to-chart
description: "Turn a pasted spreadsheet, CSV or table into the chart that fits its shape on tierlistmaps.com (a 2x2 from two number columns, a tier list or leaderboard from one score, a radar from several scores, a funnel from stages, a Sankey from flows, a map from a country column), then give an edit link and a PNG. Use when someone pastes rows from Google Sheets, Excel, Airtable or Notion and says \"chart this\", \"visualize this\", \"turn this into a chart\" or \"make this a graphic\"."
---

# Turn a spreadsheet into a chart

Paste rows from Sheets or Excel: get the right chart (2x2, tier list, leaderboard, radar, funnel, map).

Example prompt: "Turn this into a chart: <pasted rows of 12 front end frameworks with GitHub stars, forks and open issues>."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Read the table. Find the name column, the number columns and any category, country or stage column.
2. Choose the chart from the shape (say which and why in one line):
   | The data | Chart | How |
   |---|---|---|
   | names + 2 numbers | 2x2 (`quadrant`) | scale each number to -1..1 (min to max, or around the median); axes named after the columns |
   | names + 1 score, to judge | tier list (`tier`) | quantiles into S to D |
   | names + 1 value, exact | leaderboard (`leaderboard`) | `value`, `metric`, `unit`; `delta` if there is a change column |
   | names + 3 to 10 scores | radar (`radar`) | `criteria` = the score columns, `scores` per item; best for 2 to 5 items |
   | stages + counts | funnel (`funnel`) | `stages: [{name, value}]` |
   | from, to, amount | Sankey (`sankey`) | each node an item, `to: {"Target": amount}` |
   | country or state + value | map (`geo`) | follow the csv-country-map skill |
   | names + groups | market map (`marketmap`) or Venn (`venn`) | `sections` or `sets` |
3. `create_map` with that mode, a title that states the finding ("Notion is the only cheap tool rated over 4.6"), and `subtitle` with the source.
4. `add_items`: give companies a `domain` for the logo; place each by the rules above.
5. Never invent rows or round away a value the person will check: keep exact numbers in `sub` where they matter.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/spreadsheet-to-chart.png
