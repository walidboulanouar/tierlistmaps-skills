---
name: stream-overlay
description: "Set up a live vote for a stream, a class or a meetup on tierlistmaps.com: the audience votes from their phones with a join code, and a browser-source overlay for OBS or Streamlabs shows the tier list, bracket or alignment chart filling in live. Use when someone says \"stream overlay\", \"let chat vote\", \"OBS tier list\", \"live tier list with my viewers\", \"Twitch vote\", or \"audience vote at a meetup\"."
---

# Stream overlay with live votes

Chat votes from their phones, the tier list fills on stream: an OBS browser source in one step.

Example prompt: "Set up a live tier list vote of the Pokemon starters for my stream tonight."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Live votes start from a template. Find one: `list_presets` (MCP) or `curl -s https://tierlistmaps.com/api/v1/presets`, and match the topic; or take the `tierlistmaps.com/t/<slug>` link the person gives. Use the slug (the part after `/t/`).
2. Pick the kind: `tier` (a tier vote, item by item), `bracket` (head to head), `winner` (winner stays on), `square` (an alignment chart vote) or `region` (a map vote). Not every template fits every kind; the API says so.
3. Start it (REST):
   `curl -s https://tierlistmaps.com/api/live -H 'content-type: application/json' -d '{"template":"<slug>","kind":"tier","count":12,"order":"fans","timer":20}'`
   `count` is how many items (0 for all), `order` is `fans` (the most voted first), `random` or `list`, `timer` the seconds per round. Add `"public": true` to list it on tierlistmaps.com/live/now.
4. The answer has:
   - `hostUrl`: the host controls (next round, close a round). Keep it private.
   - `joinUrl` and `qrUrl`: show these to the audience; they vote with no account.
   - `overlayUrl`: add it in OBS as a Browser Source (1920x1080, "Shutdown source when not visible" off). It updates within a second of each vote.
   - `editUrl` and `mapId`: the result map, to export as a PNG at the end.
5. Tell the person: open `hostUrl` before going live, put the QR on screen, press Next round for each item. The vote lasts a few hours.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/stream-overlay.png
