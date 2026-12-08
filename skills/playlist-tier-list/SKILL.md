---
name: playlist-tier-list
description: "Turn a pasted music export (a Spotify playlist CSV from Exportify, an Apple Music or YouTube Music list, Last.fm top artists, or any \"artist - track\" list) into a tier list of artists, albums or tracks with pictures on tierlistmaps.com, then give an edit link and a PNG. Use when someone pastes a playlist or a listening history and says \"rank this\", \"tier list my playlist\", \"rank my top artists\" or \"my Spotify wrapped as a tier list\"."
---

# Rank my playlist

Paste a Spotify, Apple Music or Last.fm export and get your artists or albums as a tier list.

Example prompt: "Here is my playlist export (Exportify CSV): <pasted rows>. Rank the artists in it as a tier list."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Read the export. Exportify CSV has the columns "Track Name", "Artist Name(s)", "Album Name", "Added At"; Last.fm has artist and play count; a plain list is usually "Artist - Track". Parse what is there.
2. Choose what to rank: artists (the default), albums or tracks. Count how often each appears (or use the play counts) and keep the top 12 to 40.
3. Tier rule: by plays or appearances unless the person gives a rule. Top 10% in S, then A, B, C, D. Put the count in `sub` ("14 tracks").
4. `create_map` with `mode: "tier"`, title like "My playlist, ranked by artist", subtitle with the source ("From 212 tracks in Late night drive").
5. `add_items` with `label` (the artist or album), `imageQuery` set to the artist or "album name artist" and `imageSearch: "web"` (a personal ranking: the server keeps the first picture whose title names every word), and the `tier`.
6. Never ask for a Spotify login or token: work only from what the person pasted.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/playlist-tier-list.png
