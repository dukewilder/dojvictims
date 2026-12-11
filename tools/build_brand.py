# Builds the broadcast brand pack into brand/. Run from the repo root:  python3 tools/build_brand.py [name-filter]
# Every raster is rendered by Chromium from HTML using the site's own font file, so the pack matches the site.
import os, sys, shutil
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from playwright.sync_api import sync_playwright

R = os.path.abspath('.')
B = R + '/brand'
FONT = R + '/fonts/Archivo-Variable.woff2'
BLUE, DEEP, INK, RED, WHITE, SKY, PAPER, NAVYTXT = '#0A3161', '#061E40', '#04142C', '#B31942', '#FFFFFF', '#C7D3E6', '#EEF1F5', '#0A1F3D'
ONLY = sys.argv[1] if len(sys.argv) > 1 else ''

# ---------- Lady Justice in white (from the gold master's alpha) ----------
LJ = B + '/lady-justice-white.png'
if not os.path.exists(LJ):
    g = Image.open(B + '/lady-justice-gold.png').convert('RGBA')
    w = Image.new('RGBA', g.size, (255, 255, 255, 0)); w.putalpha(g.getchannel('A')); w.save(LJ)

# ---------- outlined bug SVGs ----------
font = instancer.instantiateVariableFont(TTFont(FONT), {'wght': 900, 'wdth': 62})
gs = font.getGlyphSet(); cmap = font.getBestCmap(); hmtx = font['hmtx']; upm = font['head'].unitsPerEm
cap = font['OS/2'].sCapHeight
def outline(text, x0=0, track=0):
    pen = SVGPathPen(gs); x = x0
    for ch in text:
        g = cmap[ord(ch)]; gs[g].draw(TransformPen(pen, (1, 0, 0, -1, x, 0))); x += hmtx[g][0] + track
    return pen.getCommands(), x
def bug_svg(victims_fill):
    tr = 0.01 * upm
    pad_x, pad_top, pad_bot, gap = 0.2 * upm, 0.13 * upm, 0.1 * upm, 0.22 * upm
    d1, x1 = outline('DOJ', pad_x, tr)
    box_w = x1 - tr + pad_x
    d2, x2 = outline('VICTIMS', box_w + gap, tr)
    W = x2 - tr; top = -cap - pad_top; H = cap + pad_top + pad_bot
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top:.0f} {W:.0f} {H:.0f}">'
            f'<rect x="0" y="{top:.0f}" width="{box_w:.0f}" height="{H:.0f}" fill="{RED}"/>'
            f'<path fill="{WHITE}" d="{d1}"/><path fill="{victims_fill}" d="{d2}"/></svg>')
os.makedirs(B + '/logo', exist_ok=True)
open(B + '/logo/bug-white.svg', 'w').write(bug_svg(WHITE))
open(B + '/logo/bug-blue.svg', 'w').write(bug_svg(BLUE))

# ---------- shared HTML ----------
CSS = f'''@font-face{{font-family:A;src:url(file://{FONT}) format('woff2');font-weight:100 900;font-stretch:62% 125%}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:100%;height:100%;overflow:hidden}}
body{{position:relative;font-family:A;color:{WHITE};background:{DEEP}}}
.d{{font-stretch:62%;font-weight:850;text-transform:uppercase;letter-spacing:.005em}}
.bug{{display:inline-flex;align-items:baseline;gap:.22em;font-stretch:62%;font-weight:850;text-transform:uppercase;line-height:1;letter-spacing:.01em;white-space:nowrap}}
.bug b{{font-weight:900;padding:.1em .2em .04em;background:{RED};color:{WHITE}}}
.h{{font-stretch:62%;font-weight:850;text-transform:uppercase;line-height:.9;letter-spacing:.005em}}
.chy{{display:inline-block;background:{WHITE};color:{BLUE};font-stretch:62%;font-weight:850;text-transform:uppercase;line-height:1;letter-spacing:.01em;border-bottom:.24em solid {RED};padding:.36em .62em .3em}}
.p{{font-stretch:100%;font-weight:400;line-height:1.45;color:{SKY}}}
.url{{font-stretch:100%;font-weight:700;color:{WHITE};letter-spacing:.01em}}
.lj{{display:block;width:100%;height:auto}}
.pl{{display:flex;align-items:flex-start;gap:2%}}
.pl span{{flex:1;display:flex;flex-direction:column;gap:var(--g)}}
.pl i{{display:block;height:var(--hv);background:{WHITE}}}
.pl em{{display:block;height:max(1px,calc(var(--hv) / 3));background:{WHITE};opacity:.8}}
.pl svg{{flex:none;width:var(--st);height:var(--st);margin-top:calc((var(--hv) - var(--st)) / 2);fill:{WHITE}}}
.abs{{position:absolute}}
'''
STAR = '<svg viewBox="0 0 24 24"><path d="M12 1.5l3.09 7.26 7.86.69-5.96 5.2 1.78 7.7L12 18.27 5.23 22.35l1.78-7.7-5.96-5.2 7.86-.69z"/></svg>'
def lady(width):  # Lady Justice on her plinth, white, `width` px wide
    hv = max(2, width * .005); return (f'<div style="width:{width}px"><img class="lj" src="file://{LJ}"><div class="pl" style="--hv:{hv:.1f}px;--g:{hv:.1f}px;--st:{width*.03:.1f}px">'
            f'<span><i></i><em></em></span>{STAR}<span><i></i><em></em></span></div></div>')
BUG = '<b>DOJ</b>Victims'
HEAD2 = 'Biden’s DOJ locked them up<br>to send a message.'
HEAD3 = 'Biden’s DOJ<br>locked them up<br>to send a message.'
ASK = 'One signature from the President brings them home.'

jobs = {}
def job(name, w, h, body, bg=None, transparent=False):
    jobs[name] = (w, h, f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{"body{background:"+bg+"}" if bg else ""}{"body{background:transparent}" if transparent else ""}</style></head><body>{body}</body></html>', transparent)

# ---------- logos ----------
job('logo/bug-on-blue-2400x1000.png', 2400, 1000, f'<div class="abs bug" style="left:50%;top:50%;transform:translate(-50%,-48%);font-size:300px">{BUG}</div>')
job('logo/bug-white-transparent-3000.png', 3000, 760, f'<div class="abs bug" style="left:50%;top:50%;transform:translate(-50%,-48%);font-size:500px">{BUG}</div>', transparent=True)
job('logo/bug-blue-transparent-3000.png', 3000, 760, f'<div class="abs bug" style="left:50%;top:50%;transform:translate(-50%,-48%);font-size:500px;color:{BLUE}">{BUG}</div>', transparent=True)
def lockup(color_bug):
    return (f'<div class="abs" style="left:50%;top:50%;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center">'
            f'{lady(1500)}<div class="bug" style="font-size:280px;margin-top:120px;{color_bug}">{BUG}</div></div>')
job('logo/lockup-lady-justice-on-blue-2400x1600.png', 2400, 1600, lockup(''))
job('logo/lockup-lady-justice-white-transparent-2400x1600.png', 2400, 1600, lockup(''), transparent=True)

# ---------- avatars (circle-safe) ----------
job('avatar/avatar-doj-1000.png', 1000, 1000, f'<div class="abs bug" style="left:50%;top:50%;transform:translate(-50%,-47%);font-size:330px"><b style="padding:.1em .22em .04em">DOJ</b></div>', bg=RED)
job('avatar/avatar-lady-justice-1000.png', 1000, 1000, f'<div class="abs" style="left:50%;top:50%;transform:translate(-50%,-56%)">{lady(720)}</div>', bg=DEEP)

# ---------- social ----------
def chy(fs, extra=''): return f'<div class="chy" style="font-size:{fs}px;{extra}">{ASK}</div>'
# X header: the profile picture covers the lower left, so everything sits right of x=400
job('social/x-header-1500x500.png', 1500, 500,
    f'<div class="abs bug" style="left:420px;top:62px;font-size:40px">{BUG}</div>'
    f'<div class="abs h" style="left:420px;top:138px;font-size:68px;white-space:nowrap">{HEAD2}</div>'
    f'<div class="abs" style="right:52px;top:168px">{lady(200)}</div>'
    f'<div class="abs" style="left:400px;bottom:58px">{chy(30, "padding-left:20px")}</div>')
# LinkedIn: profile picture covers the left on desktop
job('social/linkedin-banner-1584x396.png', 1584, 396,
    f'<div class="abs bug" style="left:420px;top:48px;font-size:34px">{BUG}</div>'
    f'<div class="abs h" style="left:420px;top:108px;font-size:62px;white-space:nowrap">{HEAD2}</div>'
    f'<div class="abs" style="left:400px;bottom:40px">{chy(26, "padding-left:20px")}</div>'
    f'<div class="abs" style="right:64px;top:128px">{lady(220)}</div>')
# Facebook: phones crop the sides, so the message sits in the middle 68%
job('social/facebook-cover-1640x624.png', 1640, 624,
    f'<div class="abs" style="left:50%;top:50%;transform:translate(-50%,-50%);width:1040px">'
    f'<div class="bug" style="font-size:40px">{BUG}</div>'
    f'<div class="h" style="font-size:92px;margin-top:30px;white-space:nowrap">{HEAD2}</div>'
    f'<div style="margin-top:34px">{chy(30)}</div></div>')
# YouTube: everything inside the 1546x423 safe area in the middle
job('social/youtube-banner-2560x1440.png', 2560, 1440,
    f'<div class="abs" style="left:50%;top:50%;transform:translate(-50%,-50%);width:1500px;height:400px;display:flex;align-items:center;gap:70px">'
    f'<div style="flex:none">{lady(330)}</div>'
    f'<div><div class="bug" style="font-size:38px">{BUG}</div><div class="h" style="font-size:86px;margin-top:22px;white-space:nowrap">{HEAD2}</div>'
    f'<div style="margin-top:26px">{chy(28)}</div></div></div>')
job('social/og-1200x630.png', 1200, 630,
    f'<div class="abs bug" style="left:64px;top:54px;font-size:40px">{BUG}</div>'
    f'<div class="abs h" style="left:64px;top:204px;font-size:96px;white-space:nowrap">{HEAD2}</div>'
    f'<div class="abs" style="left:0;bottom:62px">{chy(34, "padding-left:64px")}</div>')
job('social/square-post-1080x1080.png', 1080, 1080,
    f'<div class="abs" style="left:0;top:84px;bottom:84px;right:0;display:flex;flex-direction:column">'
    f'<div class="bug" style="font-size:46px;margin-left:84px;align-self:flex-start">{BUG}</div>'
    f'<div class="h" style="font-size:112px;margin:auto 0 0 84px;white-space:nowrap">{HEAD3}</div>'
    f'<div style="margin-top:44px">{chy(36, "padding-left:84px")}</div>'
    f'<div class="url" style="font-size:32px;margin:auto 0 0 84px">Submit a name at <span style="border-bottom:4px solid {RED}">dojvictims.com</span></div></div>')
# Story: clear of the top 250px and bottom 300px where the app draws its own controls
job('social/story-1080x1920.png', 1080, 1920,
    f'<div class="abs" style="left:0;right:0;top:280px;bottom:330px;display:flex;flex-direction:column">'
    f'<div class="bug" style="font-size:54px;margin-left:84px;align-self:flex-start">{BUG}</div>'
    f'<div style="margin:auto 0 0 84px">{lady(420)}</div>'
    f'<div class="h" style="font-size:116px;margin:56px 0 0 84px;white-space:nowrap">{HEAD3}</div>'
    f'<div class="p" style="font-size:36px;margin:34px 84px 0">The Biden administration used the DOJ and the SEC to prosecute hardworking Americans and throw them in prison.</div>'
    f'<div style="margin-top:48px">{chy(36, "padding-left:84px")}</div>'
    f'<div class="url" style="font-size:38px;margin:auto 0 0 84px">Submit a name at <span style="border-bottom:5px solid {RED}">dojvictims.com</span></div></div>')

# ---------- brand sheet ----------
def sw(name, hexv, role, dark=False):
    return (f'<div style="width:200px"><div style="height:96px;background:{hexv};box-shadow:inset 0 0 0 1px rgba(255,255,255,.18)"></div>'
            f'<div style="margin-top:12px;font-weight:800;font-size:19px">{name}</div><div style="font-size:16px;color:{SKY};margin-top:2px">{hexv} &nbsp;{role}</div></div>')
sheet = (f'<div class="abs" style="left:96px;top:84px;right:96px;bottom:84px;display:grid;grid-template-columns:760px 1fr;column-gap:96px">'
         f'<div><div class="bug" style="font-size:72px">{BUG}</div>'
         f'<div class="h" style="font-size:100px;margin-top:84px;white-space:nowrap">{HEAD3}</div>'
         f'<div style="margin-top:46px">{chy(30)}</div>'
         f'<div style="margin-top:96px;display:flex;align-items:flex-end;gap:44px">{lady(300)}'
         f'<div style="display:flex;gap:22px"><img src="file://{B}/avatar/avatar-doj-1000.png" style="width:132px;height:132px;border-radius:50%;box-shadow:0 0 0 2px rgba(255,255,255,.35)">'
         f'<img src="file://{B}/avatar/avatar-lady-justice-1000.png" style="width:132px;height:132px;border-radius:50%;box-shadow:0 0 0 2px rgba(255,255,255,.35)"></div></div></div>'
         f'<div style="padding-top:8px"><div style="font-size:22px;font-weight:700;color:{SKY}">Colors</div>'
         f'<div style="display:grid;grid-template-columns:repeat(3,200px);gap:30px 34px;margin-top:22px">'
         f'{sw("Old Glory Blue", BLUE, "headings")}{sw("Deep blue", DEEP, "grounds")}{sw("Ink blue", INK, "bars")}'
         f'{sw("Old Glory Red", RED, "the one action")}{sw("White", WHITE, "type on blue")}{sw("Paper", PAPER, "forms")}</div>'
         f'<div style="font-size:22px;font-weight:700;color:{SKY};margin-top:64px">Type</div>'
         f'<div class="h" style="font-size:64px;margin-top:16px">Archivo condensed</div>'
         f'<div style="font-size:19px;color:{SKY};margin-top:8px">Width 62, weight 850, capitals. Headlines, names, buttons.</div>'
         f'<div style="font-size:34px;font-weight:400;margin-top:26px">Archivo text</div>'
         f'<div style="font-size:19px;color:{SKY};margin-top:6px">Width 100, weight 400 to 800, sentence case. Everything people read.</div>'
         f'<div style="font-size:22px;font-weight:700;color:{SKY};margin-top:64px">In use</div><div style="margin-top:20px;display:flex;gap:20px;align-items:flex-start">'
         f'<img src="file://{B}/social/x-header-1500x500.png" style="width:430px;outline:1px solid rgba(255,255,255,.2)">'
         f'<img src="file://{B}/social/square-post-1080x1080.png" style="width:143px;outline:1px solid rgba(255,255,255,.2)"></div>'
         f'<div style="font-size:16px;color:{SKY};margin-top:18px">DOJ Victims is an independent citizen project. It is not a government website.</div></div></div>')
job('brand-sheet.png', 1920, 1200, sheet)

order = [k for k in jobs if k != 'brand-sheet.png'] + ['brand-sheet.png']
with sync_playwright() as p:
    br = p.chromium.launch()
    for name in order:
        if ONLY and ONLY not in name: continue
        w, h, html, tr = jobs[name]
        path = R + '/tools/_b.html'; open(path, 'w').write(html)
        pg = br.new_page(viewport={'width': w, 'height': h}); pg.goto('file://' + path)
        pg.evaluate('document.fonts.ready.then(()=>1)'); pg.wait_for_timeout(250)
        os.makedirs(os.path.dirname(B + '/' + name), exist_ok=True)
        pg.screenshot(path=B + '/' + name, omit_background=tr); pg.close(); print('made', name)
    br.close()
os.remove(R + '/tools/_b.html')
for name in ['logo/bug-white-transparent-3000.png', 'logo/bug-blue-transparent-3000.png', 'logo/lockup-lady-justice-white-transparent-2400x1600.png']:
    if ONLY and ONLY not in name: continue
    im = Image.open(B + '/' + name); bb = im.getchannel('A').getbbox(); pad = 60
    im.crop((bb[0]-pad, bb[1]-pad, bb[2]+pad, bb[3]+pad)).save(B + '/' + name)
