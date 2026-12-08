# Testing

Every skill was run end to end on 8 Dec 2026 against the live site, https://tierlistmaps.com. Each run started in a new empty folder with only that one skill installed, the prompt below, and the tierlistmaps MCP server. No question was answered by hand: the prompt ends with "Do not ask me questions: decide yourself and finish."

The runner is [`scripts/agent_test.py`](scripts/agent_test.py). The transcript of every run (tool calls, the reply, the map id) is in [`tests/runs/`](tests/runs). Our runs send a test header so they do not use the site's per-address limits; everything else is the same as for anyone.

## Claude Code 2.1.337 (20 of 20 skills)

Clean config: a new empty `CLAUDE_CONFIG_DIR` per run, the skill in the project `.claude/skills/<name>/`, the server from `--mcp-config` with `--strict-mcp-config`, and `claude -p`. Allowed tools: the tierlistmaps server, Skill, WebFetch, WebSearch, Read, and Bash for `curl`, `gh` and `python3`.

| Skill | Seconds | Loaded the skill | Tools called | Result |
|---|---|---|---|---|
| alignment-chart | 44 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/0cf6zfebwi), [PNG](examples/alignment-chart.png) |
| bingo-card | 18 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/pnp19382as), [PNG](examples/bingo-card.png) |
| bracket | 43 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/lsm0jbcgua), [PNG](examples/bracket.png) |
| classroom-activity | 122 | yes | create_map, add_items, update_items, update_map, show_map | [map](https://tierlistmaps.com/s/29kw386mh4), [PNG](examples/classroom-activity.png) |
| competitor-2x2 | 38 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/j202612yrk), [PNG](examples/competitor-2x2.png) |
| csv-country-map | 22 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/ivxtmd4xnl), [PNG](examples/csv-country-map.png) |
| github-stars-tier-list | 70 | yes | create_map, add_items, update_items, show_map | [map](https://tierlistmaps.com/s/aexnyy6orn), [PNG](examples/github-stars-tier-list.png) |
| how-cooked-map | 31 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/vz0179v46y), [PNG](examples/how-cooked-map.png) |
| iceberg-chart | 36 | yes | create_map, add_items, show_map, update_items | [map](https://tierlistmaps.com/s/emxd9cq7hy), [PNG](examples/iceberg-chart.png) |
| linkedin-carousel | 25 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/0s6i77j6ib), [PNG](examples/linkedin-carousel.png) |
| meme-chart | 18 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/gn9g9yfze8), [PNG](examples/meme-chart.png) |
| mount-rushmore | 22 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/2j4nddx7or), [PNG](examples/mount-rushmore.png) |
| playlist-tier-list | 41 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/ehp1aykfq1), [PNG](examples/playlist-tier-list.png) |
| spreadsheet-to-chart | 24 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/g3171u6j07), [PNG](examples/spreadsheet-to-chart.png) |
| starter-pack | 45 | yes | create_map, add_items, update_items, show_map | [map](https://tierlistmaps.com/s/1a92nkor7t), [PNG](examples/starter-pack.png) |
| stream-overlay | 21 | yes | REST over curl | [map](https://tierlistmaps.com/s/i1f1kmz0bl), [PNG](examples/stream-overlay.png) |
| tech-market-map | 41 | yes | create_map, add_items, update_items, show_map | [map](https://tierlistmaps.com/s/q5si8l88mu), [PNG](examples/tech-market-map.png) |
| tier-list-from-url | 97 | yes | create_map, add_items, update_items, show_map | [map](https://tierlistmaps.com/s/oi6d9jzlq0), [PNG](examples/tier-list-from-url.png) |
| venn-diagram | 34 | yes | create_map, add_items, show_map | [map](https://tierlistmaps.com/s/xyclg1cf6t), [PNG](examples/venn-diagram.png) |
| weekly-news-tier-list | 138 | yes | create_map, add_items, update_items, show_map | [map](https://tierlistmaps.com/s/zabzuc1mrm), [PNG](examples/weekly-news-tier-list.png) |

Every run created the map, filled it and replied with the edit link and the PNG link. Three skills were rewritten after their first run and run again, because the first PNG was not good enough:

- weekly-news-tier-list: long tier names and headlines were cut off in the PNG. Tier names are now 3 to 5 letters and the headline goes in `sub`.
- github-stars-tier-list: one owner's avatar repeated on most tiles. It now prefers each repo's homepage logo, and the example uses an account with varied stars.
- tech-market-map: some logos were missing. The skill now checks the `logo` of every item and fixes or drops the misses. A few tiles still show logos that are white on a white tile.

The stream-overlay example image is the host view of the live vote the skill started (join code, QR code, overlay links), taken with Playwright at 1440 px, because the map itself is empty until people vote.

## Codex CLI 0.172.0 (3 skills)

A new `CODEX_HOME` per run with only the login and the tierlistmaps server (`default_tools_approval_mode = "approve"`), the skill in the project `.agents/skills/<name>/`, and `codex exec --sandbox danger-full-access`. Codex found each skill in `.agents/skills` and read it before acting.

| Skill | Seconds | Tools called | Result |
|---|---|---|---|
| bingo-card | 26 | create_map, add_items, get_map, show_map | [map](https://tierlistmaps.com/m/wojmy4bXOvFo) |
| competitor-2x2 | 135 | create_map, add_items, show_map (plus curl and a local browser check) | [map](https://tierlistmaps.com/m/p16TGr9gPoIU) |
| csv-country-map | 28 | create_map, set_levels, add_items, update_map, show_map | [map](https://tierlistmaps.com/m/ss0TWoRtFx8S) |

On competitor-2x2, Codex also used a browser tool it found on the test machine for its research. The map and the reply followed the skill.

## Gemini CLI 0.70.0 (1 skill)

The skill in the project `.gemini/skills/<name>/`, the server in the project `.gemini/settings.json`, `gemini -p --yolo`. The default model had used up its daily quota on the test key, so the run used `-m gemini-3.5-flash-lite`.

| Skill | Seconds | Tools called | Result |
|---|---|---|---|
| mount-rushmore | 106 | activate_skill, create_map, add_items, show_map | [map](https://tierlistmaps.com/m/h4zoHnkjnQe2) |

A second Gemini run (csv-country-map) stopped on the same quota error before it started, so it is not counted.

## Install checks

- `claude plugin validate .` passes for this repository (marketplace and plugin).
- The plugin install from GitHub is checked in the tierlistmaps-mcp repository: `claude plugin marketplace add walidboulanouar/tierlistmaps-mcp`, `claude plugin install tierlistmaps@tierlistmaps`, then `claude plugin details tierlistmaps` lists the MCP server and all 21 skills (the 20 here plus the general `tierlistmaps` skill).

## Run them yourself

```bash
python3 scripts/agent_test.py claude mount-rushmore      # needs Claude Code signed in
python3 scripts/agent_test.py codex bingo-card
python3 scripts/agent_test.py gemini mount-rushmore
```
