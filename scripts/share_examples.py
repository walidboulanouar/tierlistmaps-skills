"""Pin each example map with a share link (kept while people view it) and write examples/examples.json.

    secret-run exec --use MAPS_TEST_KEY -- python3 scripts/share_examples.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import tlm  # noqa: E402
from skills_src import SKILLS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = {}
for s in SKILLS:
    run = json.load(open(os.path.join(ROOT, 'tests', 'runs', f'claude-{s["name"]}.json')))
    m = re.search(r'tierlistmaps\.com/m/([A-Za-z0-9]{12})[^\s)#]*#edit=([A-Za-z0-9_-]+)', run['reply'])
    if not m:
        print('no edit link in', s['name'])
        continue
    mid, tok = m.group(1), m.group(2)
    r = tlm.call('POST', f'/api/maps/{mid}/share', {'kind': 'share'}, tok)
    extra = {}
    crowd = re.search(r'https://alignmentchart\.app/chart/[a-z0-9-]+', run['reply'])
    if crowd:
        extra['crowdUrl'] = crowd.group(0)
    out[s['name']] = {'mapId': mid, 'url': r['url'], 'agent': 'Claude Code', 'date': run['date'], **extra}
    print(s['name'], r['url'], r.get('pinned'))
json.dump(out, open(os.path.join(ROOT, 'examples', 'examples.json'), 'w'), indent=2)
