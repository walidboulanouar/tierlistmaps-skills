---
name: how-cooked-map
description: "Make a \"How cooked is your X?\" map on tierlistmaps.com: a 2x2 with Cooked to Cracked across and an outcome up the side, filled with 20 to 34 short, funny, true-to-life habits, then give an edit link and a PNG. Use when someone says \"how cooked is my stack\", \"how cooked is your outbound\", \"cooked or cracked map\", or wants a funny viral map about habits in a job, hobby or tool."
---

# How cooked is your X

The viral "how cooked is your stack" map for any topic: 20 to 34 habits from cooked to cracked.

Example prompt: "Make a how cooked is your product launch map."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Pick the topic and the outcome axis. Across is always `left: "Cooked"`, `right: "Cracked"`. Up the side is what the habit gets you: for outbound "Books meetings" (top) to "Gets you blocked" (bottom); for a launch "Gets users" to "Gets ignored"; for a stack "Ships" to "Breaks prod".
2. Write `corners` as four short verdicts: `tl` "Cooked but it works", `tr` "Cracked and it works", `bl` "Cooked and it shows", `br` "Cracked, nobody noticed".
3. Write 20 to 34 habits. Each `label` is 2 to 5 words, specific and recognizable ("Launching on a Friday", "Waitlist of 12 people", "Changelog nobody reads"). Some get a `sub`: one dry line that lands the joke ("it worked once, in 2019"). Specific beats generic; no insults about people or groups.
4. Place each with `x` (-1 cooked to 1 cracked) and `y` (-1 bad outcome to 1 good). Use all four corners, and put a few in surprising places: that is what people share.
5. `create_map` with `mode: "quadrant"`, `title: "How cooked is your *launch*?"` (the stars color the word), `subtitle` like "28 launch habits. Which ones are yours?", `footer: "Send this to the founder who launched on a Friday"`.
6. `add_items` with all the habits. Habits that are tools or companies get a `domain` so their logo shows; the rest are text.
7. For a country version ("how cooked is each country at X"), use the csv-country-map skill style instead: `mode: "geo"` with one funny note per country.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/how-cooked-map.png
