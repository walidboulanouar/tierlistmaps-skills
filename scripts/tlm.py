"""A tiny REST client for tierlistmaps.com, used by our example runs (scripts/examples.py).

The skills themselves call the MCP tools or curl; this is only for us. When MAPS_TEST_KEY is set, every request
carries X-Maps-Test, so example runs never use up the owner's caps.
"""
import json
import os
import ssl
import urllib.error
import urllib.request

BASE = os.environ.get('TLM_BASE', 'https://tierlistmaps.com').rstrip('/')
KEY = os.environ.get('MAPS_TEST_KEY', '')
UA = 'tierlistmaps-skills/1.0 (+https://github.com/walidboulanouar/tierlistmaps-skills)'


def _ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def call(method, path, body=None, token=None, raw=False):
    h = {'user-agent': UA, 'content-type': 'application/json'}
    if KEY:
        h['X-Maps-Test'] = KEY
    if token:
        h['authorization'] = 'Bearer ' + token
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, context=_ctx(), timeout=120) as r:
            b = r.read()
            return b if raw else json.loads(b)
    except urllib.error.HTTPError as e:
        raise SystemExit(f'{method} {path}: {e.code} {e.read()[:400]!r}')


class Map:
    def __init__(self, **create):
        r = call('POST', '/api/v1/maps', create)
        self.id, self.token, self.edit, self.view = r['mapId'], r['editToken'], r['editUrl'], r['viewUrl']
        self.created = r

    def add(self, items):
        out = []
        for i in range(0, len(items), 150):
            r = call('POST', f'/api/v1/maps/{self.id}/items', {'items': items[i:i + 150]}, self.token)
            if r.get('errors'):
                print('  add errors:', r['errors'][:5])
            out += r['added']
        return out

    def patch(self, **fields):
        r = call('PATCH', f'/api/v1/maps/{self.id}', fields, self.token)
        if r.get('errors'):
            print('  patch errors:', r['errors'])
        return r

    def levels(self, levels, legend=None, steps=None):
        body = {'levels': levels}
        if legend:
            body['legend'] = legend
        if steps is not None:
            body['steps'] = steps
        return call('PUT', f'/api/v1/maps/{self.id}/levels', body, self.token)

    def get(self):
        return call('GET', f'/api/v1/maps/{self.id}')

    def share(self):
        return call('POST', f'/api/maps/{self.id}/share', {'kind': 'share'}, self.token)
