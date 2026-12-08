---
name: weekly-news-tier-list
description: "Make a tier list of this week's news in a field (AI, crypto, football, gaming, a market) on tierlistmaps.com: find the real stories, rank them from \"Changes everything\" to \"Already forgotten\" with the source logos, then give an edit link and a PNG. Use when someone says \"weekly news tier list\", \"rank this week in AI\", \"news recap as a tier list\", or wants a recurring Friday post."
---

# Weekly news tier list

This week in any field, ranked from "changes everything" to "already forgotten".

Example prompt: "Make a tier list of this week's AI news."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Find the week's stories with web search or news search: the last 7 days only. Aim for 10 to 20 real stories. Check the date of each one; drop anything older.
2. Each story is one tile: `label` is the short name of the thing in the news, 12 characters or fewer ("Gemini 4", "Qwen4 35B", "Nvidia -9%"), and `sub` is the headline in one line ("Google ships real-time voice models").
3. Picture: the main company in the story (`domain`, for example `openai.com`), else the publisher's domain.
4. Tiers: `["Huge", "Big", "Okay", "Meh", "Gone"]` (short, so the PNG shows them whole), or the person's own.
5. `create_map` with `mode: "tier"`, the tiers, a title like "This week in AI, ranked", `subtitle` with the dates and the scale ("1 to 7 Dec 2026. Huge = changes everything, Gone = already forgotten"), and `footer` for the author if they gave a name.
6. `add_items` with every story in its tier.
7. In the reply, list each story with its source link, so the person can check it before posting. Never make up a story: if the week was quiet, use fewer items.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/weekly-news-tier-list.png
