---
name: tier-list-from-url
description: "Turn the list on any web page (an article, a \"best of\" post, a Wikipedia list, a docs page, a product directory) into a tier list with logos or pictures on tierlistmaps.com, then give an edit link and a PNG. Use when someone pastes a URL and says \"tier list this\", \"rank these\", \"make a tier list from this page\", or pastes a long list of names."
---

# Tier list from any page

Paste a link to a list, an article or a ranking and get it back as a tier list with logos.

Example prompt: "Make a tier list from https://en.wikipedia.org/wiki/List_of_Pixar_films (feature films only), ranked by how well each one holds up."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Read the page. Use your web fetch tool, or `curl -sL <url>` and read the HTML. If the person pasted the list itself, use that.
2. Pull out the list: 8 to 40 items is the sweet spot. Drop navigation, ads and duplicates. Keep the names short ("Toy Story 2", not "Toy Story 2 (1999 film)").
3. Pick the ranking rule. Use the person's rule if they gave one. If not, pick one that fits the page and say it in the subtitle ("Ranked by how well they hold up").
4. Pick a picture source for each item:
   - companies, apps, sites, brands: `domain` (for example `linear.app`); the server fetches the logo.
   - films, games, books, characters, people: `imageQuery` with the name, and `imageSearch: "web"` for posters and covers (a personal ranking), or leave the default free search for Creative Commons pictures.
   - anything else: `imageQuery`, or no picture (a text tile).
5. `create_map` with `mode: "tier"`, a short title, `subtitle` with the rule and the source ("From Wikipedia, ranked by rewatch value"). Keep the default tiers S to D unless the person wants others.
6. `add_items` with every item and its `tier`. Spread them: about 10% in S, 20% in A, 35% in B, 25% in C, 10% in D.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/tier-list-from-url.png
