---
name: alignment-chart
description: "Make an alignment chart (the 3x3 Lawful/Neutral/Chaotic by Good/Neutral/Evil grid, or custom rows and columns) of a show's characters, a team, friends, brands or anything else on tierlistmaps.com, and on request publish it as a crowd vote on alignmentchart.app, then give an edit link and a PNG. Use when someone says \"alignment chart of\", \"DnD alignment chart\", \"lawful good chaotic evil\", or \"make a chart my friends can vote on\"."
---

# Alignment chart of anything

Put a show's characters, your team or your friends on the 3x3 alignment chart, and open it to a crowd vote.

Example prompt: "Make an alignment chart of the main characters of The Office (US), and open it to a crowd vote."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. List the entries: 9 to 18 characters or people. For a show, pick the ones everyone knows. For a team or friends, use the names the person gives.
2. Place each one: `row` is Good, Neutral or Evil; `col` is Lawful, Neutral or Chaotic. One or two per square. Write a short `sub` with the reason ("follows every rule, for evil").
3. Custom charts: give `rows` and `cols` to `create_map` ("Cooks / Orders in" by "Early / On time / Late").
4. Pictures: characters get `imageQuery` with `imageSearch: "web"` ("Dwight Schrute"); companies get `domain`. Real private people (a team, friends) stay text tiles unless the person gives photo URLs.
5. `create_map` with `mode: "grid"` and a title. To also open it to a crowd vote on alignmentchart.app, add `crowd: {entries: [...names]}` (and `fast: true` for a group chat or a stream, so every square is open at once). Only do this for public topics (shows, games, brands) or when the person asks for it: a crowd chart is public by link and can be listed on the site.
6. `add_items` with every entry and its `row` and `col`.
7. Give the `crowdUrl` too when there is one: friends vote square by square, with no account.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/alignment-chart.png
