# tierlistmaps skills

20 free Agent Skills that each make one cool thing from one prompt: a tier list from any page, a competitor 2x2 from a domain, a map from a CSV, an alignment chart your friends vote on, a stream overlay, a LinkedIn carousel and more. Every skill ends with an edit link and a PNG.

They work in Claude Code, Codex, Gemini CLI and Cursor, through the [tierlistmaps MCP server](https://tierlistmaps.com/mcp) or the [REST API](https://tierlistmaps.com/developers). No account, no API key, no paid tier.

Gallery with every example: **https://tierlistmaps.com/skills**

## Install

**Claude Code, all skills plus the MCP server (one install):**

```
/plugin marketplace add walidboulanouar/tierlistmaps-mcp
/plugin install tierlistmaps@tierlistmaps
```

Or from a terminal: `claude plugin marketplace add walidboulanouar/tierlistmaps-mcp && claude plugin install tierlistmaps@tierlistmaps`. Already installed? `claude plugin marketplace update tierlistmaps` brings the new skills.

**Claude Code, skills only (this repo as a marketplace):**

```
/plugin marketplace add walidboulanouar/tierlistmaps-skills
/plugin install tierlistmaps-skills@tierlistmaps-skills
```

**Codex:**

```bash
git clone --depth 1 https://github.com/walidboulanouar/tierlistmaps-skills /tmp/tlm-skills && mkdir -p ~/.agents/skills && cp -R /tmp/tlm-skills/skills/* ~/.agents/skills/
codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp
```

**Gemini CLI:**

```bash
gemini skills install https://github.com/walidboulanouar/tierlistmaps-skills --path skills/tier-list-from-url
gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp
```

(one `skills install` per skill; each skill's line is in the table on [tierlistmaps.com/skills](https://tierlistmaps.com/skills))

**Cursor:**

```bash
git clone --depth 1 https://github.com/walidboulanouar/tierlistmaps-skills /tmp/tlm-skills && mkdir -p ~/.cursor/skills && cp -R /tmp/tlm-skills/skills/* ~/.cursor/skills/
```

Then add the MCP server with the [one-click link](https://cursor.com/en/install-mcp?name=tierlistmaps&config=eyJ1cmwiOiJodHRwczovL3RpZXJsaXN0bWFwcy5jb20vbWNwIn0%3D), or skip it: every skill falls back to the REST API with curl.

**One skill, any agent:** each skill is a single `SKILL.md`. Copy `skills/<name>/SKILL.md` into your agent's skills folder (`~/.claude/skills/<name>/`, `~/.agents/skills/<name>/`, `~/.cursor/skills/<name>/`).

## The skills

<!-- skills:start -->
| Skill | What it makes | Example |
|---|---|---|
| [Tier list from any page](skills/tier-list-from-url/SKILL.md) | Paste a link to a list, an article or a ranking and get it back as a tier list with logos. | [image](examples/tier-list-from-url.png), [open it](https://tierlistmaps.com/s/oi6d9jzlq0) |
| [Rank my GitHub stars](skills/github-stars-tier-list/SKILL.md) | Give a GitHub username and get their starred repos as a tier list with owner avatars. | [image](examples/github-stars-tier-list.png), [open it](https://tierlistmaps.com/s/aexnyy6orn) |
| [Rank my playlist](skills/playlist-tier-list/SKILL.md) | Paste a Spotify, Apple Music or Last.fm export and get your artists or albums as a tier list. | [image](examples/playlist-tier-list.png), [open it](https://tierlistmaps.com/s/ehp1aykfq1) |
| [Competitor 2x2 from a domain](skills/competitor-2x2/SKILL.md) | Give your domain, get your rivals on a positioning map with their logos. | [image](examples/competitor-2x2.png), [open it](https://tierlistmaps.com/s/j202612yrk) |
| [Map of countries from a CSV](skills/csv-country-map/SKILL.md) | Paste a CSV with a country column and a number: get a colored map with a legend. | [image](examples/csv-country-map.png), [open it](https://tierlistmaps.com/s/ivxtmd4xnl) |
| [How cooked is your X](skills/how-cooked-map/SKILL.md) | The viral "how cooked is your stack" map for any topic: 20 to 34 habits from cooked to cracked. | [image](examples/how-cooked-map.png), [open it](https://tierlistmaps.com/s/vz0179v46y) |
| [Alignment chart of anything](skills/alignment-chart/SKILL.md) | Put a show's characters, your team or your friends on the 3x3 alignment chart, and open it to a crowd vote. | [image](examples/alignment-chart.png), [open it](https://tierlistmaps.com/s/0cf6zfebwi) |
| [Weekly news tier list](skills/weekly-news-tier-list/SKILL.md) | This week in any field, ranked from "changes everything" to "already forgotten". | [image](examples/weekly-news-tier-list.png), [open it](https://tierlistmaps.com/s/zabzuc1mrm) |
| [Starter pack from a topic](skills/starter-pack/SKILL.md) | "The indie hacker starter pack": 6 to 9 framed items with captions, from one topic. | [image](examples/starter-pack.png), [open it](https://tierlistmaps.com/s/1a92nkor7t) |
| [Iceberg chart from a topic](skills/iceberg-chart/SKILL.md) | What everyone knows at the tip, what only insiders know at the bottom. | [image](examples/iceberg-chart.png), [open it](https://tierlistmaps.com/s/emxd9cq7hy) |
| [Classroom sorting activity](skills/classroom-activity/SKILL.md) | A teacher's ranking or sorting activity: students join with a code, sort the items, the class sees the results. | [image](examples/classroom-activity.png), [open it](https://tierlistmaps.com/s/29kw386mh4) |
| [Tech stack market map](skills/tech-market-map/SKILL.md) | A market map of any category, logos packed into labeled boxes. | [image](examples/tech-market-map.png), [open it](https://tierlistmaps.com/s/q5si8l88mu) |
| [Bracket from a list](skills/bracket/SKILL.md) | Seed a list into a bracket, play every matchup, and get the winner's path as a chart. | [image](examples/bracket.png), [open it](https://tierlistmaps.com/s/lsm0jbcgua) |
| [Stream overlay with live votes](skills/stream-overlay/SKILL.md) | Chat votes from their phones, the tier list fills on stream: an OBS browser source in one step. | [image](examples/stream-overlay.png), [open it](https://tierlistmaps.com/s/i1f1kmz0bl) |
| [Meme charts](skills/meme-chart/SKILL.md) | Bell curve, 5 levels of, how it started vs how it's going, hype cycle and Dunning-Kruger, from one line. | [image](examples/meme-chart.png), [open it](https://tierlistmaps.com/s/gn9g9yfze8) |
| [Turn a spreadsheet into a chart](skills/spreadsheet-to-chart/SKILL.md) | Paste rows from Sheets or Excel: get the right chart (2x2, tier list, leaderboard, radar, funnel, map). | [image](examples/spreadsheet-to-chart.png), [open it](https://tierlistmaps.com/s/g3171u6j07) |
| [Mount Rushmore of anything](skills/mount-rushmore/SKILL.md) | The all-time four of any topic, carved into the mountain. | [image](examples/mount-rushmore.png), [open it](https://tierlistmaps.com/s/2j4nddx7or) |
| [LinkedIn carousel from a playbook](skills/linkedin-carousel/SKILL.md) | A playbook or a thread becomes 3 to 8 tall cards, each exportable at 4:5 for a carousel. | [image](examples/linkedin-carousel.png), [open it](https://tierlistmaps.com/s/0s6i77j6ib) |
| [Bingo card from a topic](skills/bingo-card/SKILL.md) | Meeting bingo, conference bingo, launch day bingo: 24 squares and a free center. | [image](examples/bingo-card.png), [open it](https://tierlistmaps.com/s/pnp19382as) |
| [Venn diagram of anything](skills/venn-diagram/SKILL.md) | Two, three or four overlapping sets, filled with logos or pictures in the right overlap. | [image](examples/venn-diagram.png), [open it](https://tierlistmaps.com/s/xyclg1cf6t) |
<!-- skills:end -->

## How a skill ends

Every skill ends the same way:

- **Edit link**: open it to drag anything into place, click any text to edit it, and press Download PNG. No login.
- **PNG**: tier lists come straight from the server (`/api/v1/maps/<id>/png`). Other kinds use `tierlistmaps.com/m/<id>?download=png`, which opens the map and downloads the PNG; [`scripts/png.py`](scripts/png.py) saves it headless if you have Playwright and Chrome.

Maps are kept 7 days after their last edit. The example links in the table are shared maps, kept while people view them.

## More ways to use tierlistmaps

- [MCP server](https://tierlistmaps.com/mcp) and the [Claude Code plugin](https://github.com/walidboulanouar/tierlistmaps-mcp)
- [REST API](https://tierlistmaps.com/developers)
- [Integrations](https://tierlistmaps.com/integrations): Raycast, Obsidian, VS Code, n8n, Chrome, WordPress, Notion, Google Slides
- [Templates](https://tierlistmaps.com/templates): over 600 to start from

## Contributing

Skills are written in [`scripts/skills_src.py`](scripts/skills_src.py); `python3 scripts/build.py` writes every `SKILL.md`, `skills.json` and the table above. Open a pull request with a new skill and a real example output. See [TESTING.md](TESTING.md) for how each skill was tested.

MIT license.
