---
name: meme-chart
description: "Make a meme chart on tierlistmaps.com: the IQ bell curve meme, \"5 levels of X\", \"how it started vs how it's going\", a hype cycle or a Dunning-Kruger curve, with logos, then give an edit link and a PNG. Use when someone says \"bell curve meme\", \"midwit meme\", \"levels of\", \"how it started how it is going\", \"hype cycle of\", \"Dunning-Kruger of\", or \"make a meme about\"."
---

# Meme charts

Bell curve, 5 levels of, how it started vs how it's going, hype cycle and Dunning-Kruger, from one line.

Example prompt: "Make the bell curve meme about database choice: the dumb guy and the genius both say "just use Postgres"."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

Pick the format that fits the joke:
- **Bell curve** (`mode: "bell"`): `quotes: [left, middle, right]`, where the two ends say the same simple thing and the middle overthinks it. Optional `names` under the three people (default IQ 55, IQ 100, IQ 145). Items (logos) go in a `zone`: "left", "middle" or "right".
- **5 levels of X** (`mode: "levels"`): `sections` from lowest to highest, each `{name, note}` ("Level 1: console.log"). Items are logos on a step (`section`).
- **How it started vs how it is going** (`mode: "started"`): `sections: ["How it started", "How it's going"]`; each item is a picture with a `label` and a date in `sub`, in its `section`.
- **Hype cycle** (`mode: "hype"`): items with `phase` (trigger, peak, trough, slope, plateau) or `at` from 0 to 100.
- **Dunning-Kruger** (`mode: "dk"`): items with `phase` or `at` along confidence against competence.

Steps:
1. Write the joke first: it must work as one sentence.
2. `create_map` with the mode, a title, and the mode's fields above.
3. `add_items` with logos (`domain`) or pictures (`imageQuery`) in their zones, steps, sections or phases.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/meme-chart.png
