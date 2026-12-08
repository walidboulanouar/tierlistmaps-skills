---
name: classroom-activity
description: "Set up a classroom activity on tierlistmaps.com: a map of items students sort (a tier list, a Venn diagram, a grid, an iceberg or a map of countries to rate), then a class session with a join code, a QR code, a printable worksheet and a teacher view with the class results. Use when a teacher says \"make a sorting activity\", \"classroom quiz map\", \"students rank\", \"class activity on\", \"geography quiz\", or \"Venn diagram for my class\"."
---

# Classroom sorting activity

A teacher's ranking or sorting activity: students join with a code, sort the items, the class sees the results.

Example prompt: "Make a sorting activity for my 6th grade science class: students sort the eight planets and Pluto into rocky planets, gas giants and ice giants."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Pick the board for the lesson:
   - sort into groups: `mode: "venn"` with `sets` (2 or 3), or a market map with `sections`.
   - rank: `mode: "tier"` with tiers that fit ("Most important", "Important", "Least important").
   - two traits at once: `mode: "grid"` with `rows` and `cols`.
   - rate places: `mode: "geo"` on a region (`europe`, `us`...); students rate each place on a scale.
2. `create_map` with a clear title and a `subtitle` that is the instruction students see ("Put each planet where it belongs").
3. `add_items` with 6 to 24 items and pictures (`imageQuery` for planets, animals, places; `domain` for brands). Leave positions out: students do the sorting. For geo maps, items are not needed: the session lists the places.
4. Start the class session (REST, there is no MCP tool for it yet):
   `curl -s https://tierlistmaps.com/api/class -H "authorization: Bearer <editToken>" -H 'content-type: application/json' -d '{"mapId":"<mapId>"}'`
   For a geo map add a rating scale, for example `"scale": ["Never been", "Want to go", "Been there"]`.
5. The answer has `joinUrl` (students open it and type their name), `qrUrl` (put it on the board), `worksheetUrl` (a printable PDF) and `teacherUrl` (the teacher view with the class results; keep it private). Give all four. Sessions last a school day.
6. Also give the edit link and the PNG of the answer key: place the items yourself on a copy only if the teacher asks for one.

## Checks before you finish

- **Pictures:** the `add_items` answer gives each item's `logo`: an image path, or `letter` / `none` when no picture was found. For a brand, retry those items with `update_items` and the company's main domain (`openai.com`, not `chat.openai.com`) or an `imageUrl`; for anything else try another `imageQuery`. If nothing works, a clean text tile is fine.
- **Short text on tier lists:** the PNG shows about 12 characters of each tile label and 5 of each tier name. Keep labels short (put the detail in `sub`) and keep tier names short ("Huge", "Big", "Okay", "Meh", "Gone"); say what the tiers mean in the `subtitle`.
- **Facts:** every name, number and claim on the map must come from the person, the page or a source you read. Leave out what you could not check.

## Finish

1. With MCP, call `show_map({mapId, token})` once, when the map is filled in (clients with cards draw it in the chat).
2. Reply with:
   - **Edit link:** the `editUrl`. The person can drag anything, click any text to edit it, and download the PNG.
   - **PNG:** `https://tierlistmaps.com/api/v1/maps/<mapId>/png` (tier lists are drawn on the server). If you can run commands, save it: `curl -s https://tierlistmaps.com/api/v1/maps/<mapId>/png -o <name>.png` and give the file path too.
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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/classroom-activity.png
