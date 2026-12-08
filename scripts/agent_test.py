"""Run one skill end to end in a headless agent with a clean config, then save the PNG of the map it made.

    secret-run exec --use MAPS_TEST_KEY --use CLAUDE_CODE_OAUTH_TOKEN -- python3 scripts/agent_test.py claude <skill> [--example]
    python3 scripts/agent_test.py codex <skill>
    python3 scripts/agent_test.py gemini <skill>

Each run gets a new empty folder with only that skill installed and the tierlistmaps MCP server configured (with the
X-Maps-Test header when MAPS_TEST_KEY is set, so test runs never use the site's per-address caps). Claude Code runs
with a fresh CLAUDE_CONFIG_DIR. The transcript goes to tests/runs/<agent>-<skill>.json; --example also saves
examples/<skill>.png and records the link in examples/examples.json.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(__file__))
from skills_src import SKILLS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = os.environ.get('MAPS_TEST_KEY', '')
MCP_URL = 'https://tierlistmaps.com/mcp'


def prompt_of(name):
    s = next(x for x in SKILLS if x['name'] == name)
    p = s['prompt']
    inp = os.path.join(ROOT, 'examples', 'inputs', name + '.txt')
    if os.path.exists(inp):
        data = open(inp).read().strip()
        p = re.sub(r'<pasted[^>]*>', '\n\n' + data + '\n\n', p)
    return p + ' Use the ' + name + ' skill. Do not ask me questions: decide yourself and finish.'


def setup(agent, name):
    d = tempfile.mkdtemp(prefix=f'tlm-{agent}-{name}-')
    src = os.path.join(ROOT, 'skills', name)
    skills_dir = {'claude': '.claude/skills', 'codex': '.agents/skills', 'gemini': '.gemini/skills'}[agent]
    shutil.copytree(src, os.path.join(d, skills_dir, name))
    return d


def run_claude(d, prompt):
    cfg = tempfile.mkdtemp(prefix='tlm-cc-config-')
    server = {'type': 'http', 'url': MCP_URL}
    if KEY:
        server['headers'] = {'X-Maps-Test': '${MAPS_TEST_KEY}'}
    mcp = os.path.join(d, 'mcp.json')
    json.dump({'mcpServers': {'tierlistmaps': server}}, open(mcp, 'w'))
    env = {**os.environ, 'CLAUDE_CONFIG_DIR': cfg}
    tools = 'mcp__tierlistmaps,Skill,WebFetch,WebSearch,Read,Bash(curl:*),Bash(gh:*),Bash(python3:*)'
    cmd = ['claude', '-p', prompt, '--mcp-config', mcp, '--strict-mcp-config', '--allowedTools', tools,
           '--output-format', 'stream-json', '--verbose', '--max-turns', '60']
    p = subprocess.run(cmd, cwd=d, env=env, capture_output=True, text=True, timeout=1500)
    events = [json.loads(l) for l in p.stdout.splitlines() if l.strip().startswith('{')]
    calls = [c['name'] for e in events if e.get('type') == 'assistant' for c in e['message'].get('content', []) if c.get('type') == 'tool_use']
    result = next((e.get('result', '') for e in events if e.get('type') == 'result'), '') or p.stderr[-2000:]
    return result, calls, events


def run_codex(d, prompt):
    home = tempfile.mkdtemp(prefix='tlm-codex-home-')
    # a clean CODEX_HOME with only the login and the MCP server; the skill sits in the project's .agents/skills
    real = os.path.expanduser('~/.codex/auth.json')
    if os.path.exists(real):
        shutil.copy(real, os.path.join(home, 'auth.json'))
    hdr = f'\nhttp_headers = {{ "X-Maps-Test" = "{KEY}" }}' if KEY else ''
    open(os.path.join(home, 'config.toml'), 'w').write(
        f'[mcp_servers.tierlistmaps]\nurl = "{MCP_URL}"{hdr}\ndefault_tools_approval_mode = "approve"\n')
    env = {**os.environ, 'CODEX_HOME': home}
    cmd = ['codex', 'exec', '--skip-git-repo-check', '--sandbox', 'danger-full-access', '--json', prompt]
    p = subprocess.run(cmd, cwd=d, env=env, capture_output=True, text=True, timeout=1500)
    events = [json.loads(l) for l in p.stdout.splitlines() if l.strip().startswith('{')]
    calls = []
    result = ''
    for e in events:
        it = e.get('item') or {}
        if it.get('type') == 'mcp_tool_call' and e.get('type') == 'item.completed':
            calls.append(it.get('tool'))
        if it.get('type') == 'command_execution' and e.get('type') == 'item.completed':
            calls.append('shell: ' + str(it.get('command'))[:80])
        if it.get('type') == 'agent_message':
            result = it.get('text', result)
    return result or p.stderr[-2000:], calls, events


def run_gemini(d, prompt):
    hdr = {'headers': {'X-Maps-Test': KEY}} if KEY else {}
    os.makedirs(os.path.join(d, '.gemini'), exist_ok=True)
    json.dump({'mcpServers': {'tierlistmaps': {'httpUrl': MCP_URL, 'trust': True, **hdr}}}, open(os.path.join(d, '.gemini', 'settings.json'), 'w'))
    env = {**os.environ, 'GEMINI_CLI_TRUST_WORKSPACE': 'true'}
    cmd = ['gemini', '-p', prompt, '--yolo', '--output-format', 'json'] + (['-m', os.environ['TLM_GEMINI_MODEL']] if os.environ.get('TLM_GEMINI_MODEL') else [])
    p = subprocess.run(cmd, cwd=d, env=env, capture_output=True, text=True, timeout=1500)
    try:
        out = json.loads(p.stdout[p.stdout.index('{'):])
    except ValueError:
        return p.stdout[-2000:] + p.stderr[-2000:], [], []
    tools = (out.get('stats') or {}).get('tools', {}).get('byName', {})
    return out.get('response', ''), [f'{k} x{v.get("count")}' for k, v in tools.items()], [out]


def main():
    agent, name = sys.argv[1], sys.argv[2]
    example = '--example' in sys.argv
    d = setup(agent, name)
    prompt = prompt_of(name)
    t = time.time()
    result, calls, events = {'claude': run_claude, 'codex': run_codex, 'gemini': run_gemini}[agent](d, prompt)
    secs = round(time.time() - t)
    if KEY:
        result = result.replace(KEY, '<test key>')
    ids = re.findall(r'tierlistmaps\.com/m/([A-Za-z0-9]{12})', result)
    # the saved transcript is public: keep no edit tokens or host keys in it
    public = re.sub(r'#(edit|key)=[A-Za-z0-9_-]+', r'#\1=<removed>', result)
    rec = {'agent': agent, 'skill': name, 'prompt': prompt[:600], 'seconds': secs, 'tool_calls': calls,
           'map_ids': sorted(set(ids)), 'reply': public, 'date': time.strftime('%Y-%m-%d')}
    os.makedirs(os.path.join(ROOT, 'tests', 'runs'), exist_ok=True)
    json.dump(rec, open(os.path.join(ROOT, 'tests', 'runs', f'{agent}-{name}.json'), 'w'), indent=2)
    print(json.dumps({k: rec[k] for k in ('agent', 'skill', 'seconds', 'map_ids')}), '\n', 'calls:', calls[:40], '\n', result[-1500:])
    if example and ids:
        import png
        mid = ids[0]
        out = os.path.join(ROOT, 'examples', name + '.png')
        png.save(mid, out)
        print('saved', out)


if __name__ == '__main__':
    main()
