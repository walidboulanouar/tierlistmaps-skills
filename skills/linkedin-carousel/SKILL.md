---
name: linkedin-carousel
description: "Turn a playbook, a thread, a case study or notes into a strip of 3 to 8 tall playbook cards (label, title, big number, steps, rule, tool logos) on tierlistmaps.com, each exportable alone at 4:5 for a LinkedIn or Instagram carousel, then give an edit link and a PNG. Use when someone says \"LinkedIn carousel\", \"turn this into slides\", \"carousel from this post\", \"playbook cards\", or pastes a how-to and wants it as a visual."
---

# LinkedIn carousel from a playbook

A playbook or a thread becomes 3 to 8 tall cards, each exportable at 4:5 for a carousel.

Example prompt: "Turn this cold email playbook into a LinkedIn carousel for AY Automate: <pasted playbook>."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Split the text into 3 to 8 plays, one idea per card. Drop the filler.
2. For each card fill the same blocks:
   - `label`: "PLAY 01", "PLAY 02"...
   - `tag`: a one-word pill ("SIGNAL", "COPY", "TIMING").
   - `title`: 2 or 3 short lines; put the key words in [brackets] to color them.
   - `bigNumber` and `caption`: only a number that is in the source text ("4% to 17%" with "reply rate after the change"). Never invent a figure; leave it out instead.
   - `steps`: 3 to 5 "how to run it" steps, the key one as `{text, key: true}`.
   - `rule`: one bold sentence.
   - `stack`: the tools it uses, as domains (logos fetched).
   - `color`: alternate `paper`, `ink`, `orange`, `purple`, `yellow`, `mint`.
3. `create_map` with `mode: "cards"`, a title, `brand` (the person's company) and `author: {name}` if they gave one. Use `hideBlocks` for blocks no card fills (for example `["proof"]`).
4. `add_items` with the cards in order.
5. Tell the person: in the editor, Download gives the whole strip, or each card alone at 4:5 (LinkedIn), 1:1 or 16:9. Upload the 4:5 cards in order as a document post.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/linkedin-carousel.png
