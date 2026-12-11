# Builds the site icons from the brand: a red square with DOJ in white, set in Archivo at its
# narrowest width and heaviest weight, outlined so the icon needs no font.
# Run from the repo root:  python3 tools/build_icons.py
import io
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image
from playwright.sync_api import sync_playwright

RED, WHITE = '#B31942', '#FFFFFF'
font = instancer.instantiateVariableFont(TTFont('fonts/Archivo-Variable.woff2'), {'wght': 900, 'wdth': 62})
gs = font.getGlyphSet(); cmap = font.getBestCmap(); hmtx = font['hmtx']

def word_path(text, tracking=0):
    pen = SVGPathPen(gs); bp = BoundsPen(gs); x = 0
    for ch in text:
        g = cmap[ord(ch)]
        tp = TransformPen(pen, (1, 0, 0, -1, x, 0)); gs[g].draw(tp)
        tb = TransformPen(bp, (1, 0, 0, -1, x, 0)); gs[g].draw(tb)
        x += hmtx[g][0] + tracking
    return pen.getCommands(), bp.bounds  # bounds: xmin, ymin, xmax, ymax (y down)

d, (x0, y0, x1, y1) = word_path('DOJ', tracking=20)
S = 512; target_w = S * 0.74
k = target_w / (x1 - x0)
tx = (S - (x1 - x0) * k) / 2 - x0 * k
ty = (S - (y1 - y0) * k) / 2 - y0 * k
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">'
       f'<rect width="{S}" height="{S}" fill="{RED}"/>'
       f'<path fill="{WHITE}" transform="translate({tx:.2f} {ty:.2f}) scale({k:.5f})" d="{d}"/></svg>')
open('img/icon.svg', 'w').write(svg)

html = f'<!doctype html><html><body style="margin:0;background:transparent">{svg.replace("<svg ", "<svg width=512 height=512 ")}</body></html>'
open('tools/_icon.html', 'w').write(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 512, 'height': 512})
    import os; pg.goto('file://' + os.path.abspath('tools/_icon.html'))
    big = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA'); b.close()
os.remove('tools/_icon.html')
for size, name in [(512, 'icon-512.png'), (192, 'icon-192.png'), (180, 'apple-touch-icon.png')]:
    big.resize((size, size), Image.LANCZOS).save(name)
big.save('favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])
print('icons built')
