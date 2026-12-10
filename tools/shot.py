import sys, asyncio
from playwright.sync_api import sync_playwright
url, out, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
full = len(sys.argv) > 5 and sys.argv[5] == 'full'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
    msgs = []
    pg.on('console', lambda m: msgs.append(m.type + ': ' + m.text) if m.type in ('error','warning') else None)
    pg.on('requestfailed', lambda r: msgs.append('FAILED ' + r.url))
    pg.goto(url, wait_until='networkidle')
    pg.wait_for_timeout(1200)
    pg.screenshot(path=out, full_page=full)
    print('\n'.join(msgs[:20]))
    b.close()
