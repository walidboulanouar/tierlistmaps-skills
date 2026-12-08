---
name: bracket
description: "Run a bracket (a knockout tournament) on any list of 4, 8 or 16 things: seed them, decide every matchup with the person or by a stated rule, and draw the result as a bracket tree with pictures on tierlistmaps.com, then give an edit link and a PNG. Use when someone says \"bracket\", \"tournament of\", \"march madness of\", \"which is the best X, head to head\", or \"8 snacks enter, 1 leaves\"."
---

# Bracket from a list

Seed a list into a bracket, play every matchup, and get the winner's path as a chart.

Example prompt: "Make an 8-snack bracket and pick the winners yourself: pizza, tacos, sushi, ramen, burgers, dumplings, fries, nachos."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Take 4, 8 or 16 entries (pad with byes, or cut to the best 16). Seed them: the person's order, or your best guess at strength.
2. Play it out: ask the person to pick each matchup round by round (one message per round, all the matchups in it), or, if they say "you pick", decide by a rule you state ("tastier at 2am").
3. Draw the result as a tree with the champion on top. `create_map` with `mode: "flow"`, a title like "Best snack, the bracket" and `subtitle` "8 snacks, 7 matchups, 1 winner".
4. Add it one round at a time, top down, because each box needs its parent's id:
   - `add_items([{label: "Pizza", sub: "Champion", shape: "end", imageQuery: "pizza"}])` and keep the returned id.
   - the two finalists with `parent: <champion id>` and `sub: "Final"`.
   - each finalist's two semifinal entries with `parent: <that finalist's id>` and `sub: "Semifinal"`, and so on down to round 1.
   The same entry appears once per round it reached; that is how a bracket reads.
5. Pictures: `domain` for brands, `imageQuery` for anything else.
6. If the list is a tierlistmaps template (`list_presets`, or a `tierlistmaps.com/t/<slug>` link), also offer the live bracket where a group votes each matchup from their phones: see the stream-overlay skill with `"kind": "bracket"`.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/bracket.png
