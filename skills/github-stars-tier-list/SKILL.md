---
name: github-stars-tier-list
description: "Rank the repositories a GitHub user has starred (or any list of repos) on a tier list with each owner's avatar, on tierlistmaps.com, then give an edit link and a PNG. Use when someone says \"rank my GitHub stars\", \"tier list of my starred repos\", \"rank these repos\", or gives a GitHub username and asks for a ranking."
---

# Rank my GitHub stars

Give a GitHub username and get their starred repos as a tier list with owner avatars.

Example prompt: "Rank the GitHub stars of the user simonw: the 30 most recent, tiered by how useful they look day to day."

## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.

## Steps

1. Get the stars. With the GitHub CLI: `gh api "users/<user>/starred?per_page=100" --paginate --jq '.[] | {full_name, description, stargazers_count, html_url, owner: .owner.avatar_url}'`. Without it: `curl -s "https://api.github.com/users/<user>/starred?per_page=100"` (no token needed for public stars, 60 requests an hour). For "my stars" ask for the username, or use `gh api user/starred` when the person is signed in.
2. Keep 10 to 40 repos. By default take the most recent stars; if the person asks for "all", take the top 40 by stars.
3. Pick the ranking rule: the person's, or "how much I would miss it" judged from the description. Another good one: by stars (S over 50k, A over 10k, B over 2k, C over 500, D the rest). Say the rule in the subtitle.
4. `create_map` with `mode: "tier"`, a title like "<user>'s GitHub stars, ranked".
5. `add_items`: `label` is the repo name (without the owner, 12 characters or fewer when you can), `sub` a 3 to 6 word summary, and the `tier`. For the picture, use the repo's `homepage` as `domain` when it has its own site (it gives a real logo); otherwise use `imageUrl` with the owner's avatar (`https://avatars.githubusercontent.com/u/<id>?v=4`, a public PNG). When one owner has many of the repos, prefer homepages so the list is not the same face over and over.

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

Example output: https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/examples/github-stars-tier-list.png
