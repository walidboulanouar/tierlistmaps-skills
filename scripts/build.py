"""Write skills/<name>/SKILL.md, skills.json and the README skill table from scripts/skills_src.py.

    python3 scripts/build.py          # write
    python3 scripts/build.py --check  # fail if a generated file is out of date (CI)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from skills_src import SKILLS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = 'walidboulanouar/tierlistmaps-skills'
RAW = f'https://raw.githubusercontent.com/{REPO}/main'
UPDATED = '2026-12-08'  # the day the examples were made
SITE = 'https://tierlistmaps.com'

TOOLS = '''## Tools

This skill uses tierlistmaps.com: free, no account, no API key.

- **MCP (best):** if the `tierlistmaps` MCP server is connected, use its tools: `create_map`, `add_items`, `update_map`, `update_items`, `set_levels`, `get_map`, `show_map`, `list_presets`, `create_from_preset`. In Claude Code they show up as `mcp__tierlistmaps__<tool>` or `mcp__plugin_tierlistmaps_tierlistmaps__<tool>`. To connect it: `claude mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp` (Codex: `codex mcp add tierlistmaps --url https://tierlistmaps.com/mcp`, Gemini: `gemini mcp add --transport http tierlistmaps https://tierlistmaps.com/mcp`).
- **REST (no MCP):** the same fields over HTTP with curl. See "REST fallback" at the end.

`create_map` returns `mapId`, `editToken` and `editUrl`. Keep the `editToken`: every write needs it.
'''

CHECKS = '''## Checks before you finish

- **Pictures:** the `add_items` answer gives each item's `logo`: an image path, or `letter` / `none` when no picture was found. For a brand, retry those items with `update_items` and the company's main domain (`openai.com`, not `chat.openai.com`) or an `imageUrl`; for anything else try another `imageQuery`. If nothing works, a clean text tile is fine.
- **Short text on tier lists:** the PNG shows about 12 characters of each tile label and 5 of each tier name. Keep labels short (put the detail in `sub`) and keep tier names short ("Huge", "Big", "Okay", "Meh", "Gone"); say what the tiers mean in the `subtitle`.
- **Facts:** every name, number and claim on the map must come from the person, the page or a source you read. Leave out what you could not check.
'''

FINISH = '''## Finish

1. With MCP, call `show_map({{mapId, token}})` once, when the map is filled in (clients with cards draw it in the chat).
2. Reply with:
   - **Edit link:** the `editUrl`. The person can drag anything, click any text to edit it, and download the PNG.
   - **PNG:** {png}
3. Say in one line that the map is kept 7 days after its last edit, so they should download the PNG to keep it.
'''

PNG_TIER = '`https://tierlistmaps.com/api/v1/maps/<mapId>/png` (tier lists are drawn on the server). If you can run commands, save it: `curl -s https://tierlistmaps.com/api/v1/maps/<mapId>/png -o <name>.png` and give the file path too.'
PNG_OTHER = '`https://tierlistmaps.com/m/<mapId>?download=png` (opens the map and downloads the PNG). If you can run Python with Playwright and Chrome installed, this saves the file: `curl -fsSL https://raw.githubusercontent.com/walidboulanouar/tierlistmaps-skills/main/scripts/png.py -o png.py && python3 png.py <mapId> <name>.png`.'

REST = '''## REST fallback

No key. Every write sends the token as `Authorization: Bearer <editToken>`.

```bash
# create: the answer has mapId, editToken, editUrl
curl -s https://tierlistmaps.com/api/v1/maps -H 'content-type: application/json' \\
  -d '{"title":"My map","mode":"tier"}'
# add items (up to 150 a call): the same item fields as add_items
curl -s https://tierlistmaps.com/api/v1/maps/$ID/items -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' \\
  -d '{"items":[{"label":"Linear","domain":"linear.app","tier":"S"}]}'
# change the map itself (title, subtitle, axes, tiers...)
curl -s -X PATCH https://tierlistmaps.com/api/v1/maps/$ID -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' -d '{"subtitle":"..."}'
# geo maps: color countries 0 to 4
curl -s -X PUT https://tierlistmaps.com/api/v1/maps/$ID/levels -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' -d '{"levels":{"FR":4}}'
```

Full reference: https://tierlistmaps.com/developers (OpenAPI at https://tierlistmaps.com/api/openapi.json). Limits: 150 items a call, 300 a map, 300 calls an hour.
'''


def frontmatter(s):
    d = s['description'].replace('"', '\\"')
    return f'---\nname: {s["name"]}\ndescription: "{d}"\n---\n'


def skill_md(s):
    png = PNG_TIER if s['kind'] == 'tier' else PNG_OTHER
    ex = f'examples/{s["name"]}.png'
    return '\n'.join([
        frontmatter(s),
        f'# {s["title"]}\n',
        s['blurb'] + '\n',
        f'Example prompt: "{s["prompt"]}"\n',
        TOOLS,
        '## Steps\n',
        s['body'].strip() + '\n',
        CHECKS,
        FINISH.format(png=png),
        REST,
        f'Example output: {RAW}/{ex}\n',
    ])


def install(name):
    path = f'skills/{name}/SKILL.md'
    return {
        'claude': f'mkdir -p ~/.claude/skills/{name} && curl -fsSL {RAW}/{path} -o ~/.claude/skills/{name}/SKILL.md',
        'codex': f'mkdir -p ~/.agents/skills/{name} && curl -fsSL {RAW}/{path} -o ~/.agents/skills/{name}/SKILL.md',
        'gemini': f'gemini skills install https://github.com/{REPO} --path skills/{name}',
        'cursor': f'mkdir -p ~/.cursor/skills/{name} && curl -fsSL {RAW}/{path} -o ~/.cursor/skills/{name}/SKILL.md',
    }


def main(check=False):
    out = {}
    examples = {}
    ex_path = os.path.join(ROOT, 'examples', 'examples.json')
    if os.path.exists(ex_path):
        examples = json.load(open(ex_path))
    for s in SKILLS:
        out[f'skills/{s["name"]}/SKILL.md'] = skill_md(s)
    data = [{
        'name': s['name'], 'title': s['title'], 'blurb': s['blurb'], 'kind': s['kind'], 'prompt': s['prompt'],
        'image': f'examples/{s["name"]}.png', 'example': examples.get(s['name'], {}), 'install': install(s['name']),
        'source': f'https://github.com/{REPO}/tree/main/skills/{s["name"]}',
    } for s in SKILLS]
    out['skills.json'] = json.dumps({'repo': f'https://github.com/{REPO}', 'updated': UPDATED, 'skills': data}, indent=2) + '\n'
    # the README table between the markers
    readme_p = os.path.join(ROOT, 'README.md')
    readme = open(readme_p).read()
    a, b = '<!-- skills:start -->', '<!-- skills:end -->'
    rows = ['| Skill | What it makes | Example |', '|---|---|---|']
    for d in data:
        link = d['example'].get('url')
        rows.append(f'| [{d["title"]}](skills/{d["name"]}/SKILL.md) | {d["blurb"]} | [image]({d["image"]})' + (f', [open it]({link})' if link else '') + ' |')
    out['README.md'] = readme[:readme.index(a) + len(a)] + '\n' + '\n'.join(rows) + '\n' + readme[readme.index(b):]
    stale = []
    for rel, text in out.items():
        p = os.path.join(ROOT, rel)
        if check:
            if not os.path.exists(p) or open(p).read() != text:
                stale.append(rel)
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(text)
    if check and stale:
        sys.exit('out of date, run python3 scripts/build.py: ' + ', '.join(stale))
    print(f'{len(SKILLS)} skills' + (' up to date' if check else ' written'))


if __name__ == '__main__':
    main('--check' in sys.argv)
