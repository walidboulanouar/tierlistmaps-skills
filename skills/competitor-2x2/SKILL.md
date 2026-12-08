---
name: competitor-2x2
description: "Make a competitor positioning map (a 2x2 quadrant) from one company domain on tierlistmaps.com: find the main competitors, choose two axes that split the market, and place every company with its logo, then give an edit link and a PNG. Use when someone says \"competitor map for acme.com\", \"positioning map of our market\", \"put our competitors on a 2x2\", or \"where do we sit against X and Y\"."
---

# Competitor 2x2 from a domain

Give your domain, get your rivals on a positioning map with their logos.

Example prompt: "Make a competitor 2x2 for linear.app."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Learn what the company does: fetch its home page (web fetch or `curl -sL`) and read the title, the headline and the pricing page if there is one.
2. Find 8 to 15 real competitors. Use web search ("<company> alternatives", "<company> vs"), review sites and comparison pages. Keep companies with their own website; you need each one's domain.
3. Pick two axes that split this market, each a real trade-off buyers make. Good pairs: self-serve to sales-led, simple to powerful, cheap to premium, horizontal to vertical, open source to closed. Name the ends short: `axes: {left, right, bottom, top}`. Add `corners` that read like verdicts ("Fast and focused", "Heavy but complete").
4. Place each company with `x` and `y` from -1 to 1, based on what you read (pricing, feature lists, who they sell to). Spread them out; do not stack logos at 0,0.
5. `create_map` with `mode: "quadrant"`, title like "Where Linear sits in project tools", `accentWord` set to the company name, and `subtitle` with the basis ("Placed from public pricing and feature pages, Dec 2026").
6. `add_items` with `label`, `domain` and `x`, `y` for every company, the person's own company included.
7. In your reply, list one line per company on why it sits where it does, so the person can check it before sharing.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/competitor-2x2.png
