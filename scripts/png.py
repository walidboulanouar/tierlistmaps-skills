"""Save the PNG of any tierlistmaps map, the same file the Download PNG button gives.

    python3 scripts/png.py <mapId or map URL> out.png

Tier lists come straight from the server (GET /api/v1/maps/<id>/png). Every other kind is drawn in the browser,
so this opens <viewUrl>?download=png in a headless Chrome (Playwright, channel "chrome") and keeps the download.
When MAPS_TEST_KEY is set, the requests to tierlistmaps.com carry X-Maps-Test (used for our own example runs).
"""
import json
import os
import re
import ssl
import sys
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


def get(path):
    req = urllib.request.Request(BASE + path, headers={'user-agent': UA, **({'X-Maps-Test': KEY} if KEY else {})})
    with urllib.request.urlopen(req, context=_ctx(), timeout=60) as r:
        return r.read()


def map_id(s):
    m = re.search(r'(?:/m/)?([A-Za-z0-9]{12})(?:[?#/]|$)', s)
    if not m:
        sys.exit(f'not a map id or link: {s}')
    return m.group(1)


def save(mid, out):
    doc = json.loads(get(f'/api/v1/maps/{mid}'))
    if doc.get('mode') == 'tier':
        open(out, 'wb').write(get(f'/api/v1/maps/{mid}/png'))
        return out
    from playwright.sync_api import sync_playwright
    host = BASE.split('://', 1)[1]
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True)
        ctx = b.new_context(accept_downloads=True, viewport={'width': 1440, 'height': 1000}, device_scale_factor=1)
        if KEY:
            # only the site itself gets the header: img.tierlistmaps.com refuses the CORS preflight it would cause
            ctx.route(re.compile(rf'^https?://{re.escape(host)}/'), lambda route: route.continue_(headers={**route.request.headers, 'x-maps-test': KEY}))
        page = ctx.new_page()
        with page.expect_download(timeout=90_000) as dl:
            page.goto(f'{BASE}/m/{mid}?download=png', wait_until='domcontentloaded')
        dl.value.save_as(out)
        b.close()
    return out


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(save(map_id(sys.argv[1]), sys.argv[2]))
