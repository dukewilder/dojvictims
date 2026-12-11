# Renders the lockups, wordmark PNGs, avatar and social banners into brand/.
# The share image (og) is built from tools/og.html instead; its old job here is skipped.
import re, json, os
ONLY=[t for t in os.environ.get('ONLY','').split(',') if t]  # e.g. ONLY=lockup,square,story
from playwright.sync_api import sync_playwright
B='/home/claude/dojvictims/brand'
wm=open(B+'/logo/wordmark-gold.svg').read().replace('<svg ','<svg class="wm" ')
wmn=open(B+'/logo/wordmark-navy.svg').read().replace('<svg ','<svg class="wm" ')
dvb,dpath=open('D-path.txt').read().split('\n',1)
star='<svg class="star" viewBox="0 0 24 24"><path d="M12 1.5l3.09 7.26 7.86.69-5.96 5.2 1.78 7.7L12 18.27 5.23 22.35l1.78-7.7-5.96-5.2 7.86-.69z"/></svg>'
rule=f'<div class="rule"><span></span>{star}<span></span></div>'
star_svg='<svg viewBox="0 0 24 24"><path d="M12 1.5l3.09 7.26 7.86.69-5.96 5.2 1.78 7.7L12 18.27 5.23 22.35l1.78-7.7-5.96-5.2 7.86-.69z"/></svg>'
plinth=f'<div class="plinth"><span><i></i><b></b></span>{star_svg}<span><i></i><b></b></span></div>'
art=f'file://{B}/lady-justice-gold.png'; artn=f'file://{B}/lady-justice-navy.png'; sig=f'file://{B}/logo/signature-john-hancock-gold.png'
F='/home/claude/work/node_modules/@fontsource/'
css=f'''@font-face{{font-family:CG;src:url(file://{F}cormorant-garamond/files/cormorant-garamond-latin-700-normal.woff2);font-weight:700}}
@font-face{{font-family:CG;src:url(file://{F}cormorant-garamond/files/cormorant-garamond-latin-500-italic.woff2);font-weight:500;font-style:italic}}
*{{margin:0;box-sizing:border-box}}
body{{overflow:hidden;font-family:CG}}
.navy{{background:radial-gradient(ellipse 70% 75% at var(--gx,50%) 48%,#162A5C 0%,#0B1530 58%,#081026 100%)}}
.wm{{display:block;width:100%;height:auto}}
.art{{container-type:inline-size;margin:0 auto}} .im{{display:block;width:100%}}
.plinth{{--heavy:max(2px,.5cqw);--star:3cqw;display:flex;align-items:flex-start;gap:2cqw}} .plinth>span{{flex:1;display:flex;flex-direction:column;gap:.5cqw}}
.plinth i{{display:block;height:var(--heavy);background:#C9A961}} .plinth b{{display:block;height:max(1px,.17cqw);background:#C9A961;opacity:.8}}
.plinth svg{{flex:none;width:var(--star);height:var(--star);margin-top:calc((var(--heavy) - var(--star)) / 2);fill:#C9A961}}

.rule{{display:flex;align-items:center;gap:.9em}} .rule span{{flex:1;height:2px;background:linear-gradient(90deg,transparent,#C9A961)}} .rule span:last-child{{background:linear-gradient(90deg,#C9A961,transparent)}}
.star{{flex:none;width:1.1em;height:1.1em;fill:#C9A961}}
h1{{font-weight:700;color:#F1EADB;line-height:1}} .pr{{font-style:italic;font-weight:500;color:#C9A961}}
.sigl{{position:relative;display:flex;align-items:flex-end;gap:.4em}} .sigl .x{{font-weight:700;color:#C9A961;line-height:1;margin-bottom:-.06em}} .sigl .ln{{position:relative;flex:1;border-bottom:2px solid #C9A961}}
.sigl img{{position:absolute;left:-6%;bottom:0;width:104%;transform:translateY(50%)}}
'''
def page(w,h,body,extra='',bg='navy'): return f'<!doctype html><html><head><style>{css} body{{width:{w}px;height:{h}px}} {extra}</style></head><body class="{bg}">{body}</body></html>'
def wide(w,h,artw,fs,gap,gx='30%',pl=0,pr=0):   # art on the left half, name and line on the right
    return page(w,h,f'''<div class="w"><div class="art"><img class="im" src="{art}">{plinth}</div><div class="t"><div class="lock">{wm}</div><h1>Biden’s DOJ<br>locked them up<br>to send a message.</h1></div></div>''',
      f'''.navy{{--gx:{gx}}} .w{{position:absolute;inset:0;padding:0 {pr}px 0 {pl}px;display:flex;align-items:center;justify-content:center;gap:{gap}px}} .w .art{{width:{artw}px;margin:0;flex:none}} .t{{width:{int(artw*.92)}px;text-align:center;font-size:{fs}px}}
          .lock{{width:100%}} .rule{{margin:.55em auto 0;width:80%;font-size:.42em}} h1{{font-size:{fs*1.02}px;margin-top:.62em}}''')
jobs={}
# social
jobs['social/og-1200x630.png']=(1200,630,page(1200,630,f'''<div class="c"><div class="art"><img class="im" src="{art}">{plinth}</div><div class="lock">{wm}</div><h1>Biden’s DOJ locked them up to send a message.</h1></div>''',
  '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center} .art{width:600px} .lock{width:430px;margin-top:40px} .rule{width:440px;margin-top:16px;font-size:18px} h1{font-size:56px;margin-top:22px}'))
jobs['social/x-header-1500x500.png']=(1500,500,wide(1500,500,560,62,58,'42%',pl=330,pr=40))
jobs['social/facebook-cover-1640x624.png']=(1640,624,wide(1640,624,540,62,54,'40%'))
jobs['social/linkedin-banner-1584x396.png']=(1584,396,wide(1584,396,540,58,58,'44%',pl=330,pr=60))
jobs['social/youtube-banner-2560x1440.png']=(2560,1440,wide(2560,1440,720,82,90,'40%'))
jobs['social/square-post-1080x1080.png']=(1080,1080,page(1080,1080,f'''<div class="c"><div class="art"><img class="im" src="{art}">{plinth}</div><div class="lock">{wm}</div><h1>Biden’s DOJ locked them up<br>to send a message.</h1><div class="sigl"><span class="x">X</span><span class="ln"><img src="{sig}"></span></div><p class="pr">One signature brings them home.</p></div>''',
  '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center} .art{width:740px} .lock{width:637px;margin-top:33px} .rule{width:520px;margin-top:20px;font-size:20px} h1{font-size:78px;margin-top:40px;text-align:center} .sigl{width:520px;margin-top:66px;font-size:46px} .pr{font-size:40px;margin-top:84px}'))
jobs['social/story-1080x1920.png']=(1080,1920,page(1080,1920,f'''<div class="c"><div class="art"><img class="im" src="{art}">{plinth}</div><div class="lock">{wm}</div><h1>Biden’s DOJ<br>locked them up<br>to send a message.</h1><div class="sigl"><span class="x">X</span><span class="ln"><img src="{sig}"></span></div><p class="pr">One signature brings them home.</p></div>''',
  '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center} .art{width:1000px} .lock{width:861px;margin-top:44px} .rule{width:720px;margin-top:30px;font-size:28px} h1{font-size:120px;margin-top:110px;text-align:center} .sigl{width:780px;margin-top:130px;font-size:68px} .pr{font-size:60px;margin-top:140px}'))
# avatars
jobs['avatar/avatar-lady-justice-1000.png']=(1000,1000,page(1000,1000,f'<img src="{art}" style="position:absolute;width:2300px;left:-30px;top:150px">','.navy{--gx:52%}'))
mono=lambda size,fill='#E2C887',starc='#C9A961': f'<svg viewBox="{dvb}" style="position:absolute;left:17%;top:11%;width:66%;height:62%;fill:{fill};overflow:visible"><path d="{dpath}"/></svg><svg viewBox="0 0 24 24" style="position:absolute;left:45.5%;top:77%;width:9%;fill:{starc}"><path d="M12 1.5l3.09 7.26 7.86.69-5.96 5.2 1.78 7.7L12 18.27 5.23 22.35l1.78-7.7-5.96-5.2 7.86-.69z"/></svg>'
jobs['avatar/avatar-monogram-1000.png']=(1000,1000,page(1000,1000,mono(1000)))
# logos (transparent ones flagged)
lock=lambda art_,wm_: f'<div class="c"><div class="art"><img class="im" src="{art_}">{plinth}</div><div class="lock">{wm_}</div></div>'
lcss='.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center} .art{width:1900px} .lock{width:1636px;margin-top:84px} .rule{width:1300px;margin-top:50px;font-size:56px}'
jobs['logo/lockup-on-navy-2400x1500.png']=(2400,1500,page(2400,1500,lock(art,wm),lcss))
jobs['logo/lockup-gold-transparent-2400x1500.png']=(2400,1500,page(2400,1500,lock(art,wm),lcss,bg='')+'<!--T-->')
navyrule='.plinth i,.plinth b{background:#0B1530} .plinth svg{fill:#0B1530}'
jobs['logo/lockup-navy-transparent-2400x1500.png']=(2400,1500,page(2400,1500,lock(artn,wmn),lcss+navyrule,bg='')+'<!--T-->')
jobs['logo/wordmark-gold-transparent-3000.png']=(3000,700,page(3000,700,f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div style="width:2900px">{wm}</div></div>',bg='')+'<!--T-->')
jobs['logo/wordmark-navy-transparent-3000.png']=(3000,700,page(3000,700,f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div style="width:2900px">{wmn}</div></div>',bg='')+'<!--T-->')
jobs['logo/monogram-gold-transparent-1000.png']=(1000,1000,page(1000,1000,mono(1000),bg='')+'<!--T-->')
# icons
for n in (512,192,180):
    jobs[f'icons/icon-{n}.png']=(n,n,page(n,n,mono(n)))
jobs={k:v for k,v in jobs.items() if not any(t in k for t in ('monogram','icons/'))}
with sync_playwright() as p:
    b=p.chromium.launch()
    for path,(w,h,html) in [(k,v) for k,v in jobs.items() if 'og-1200' not in k and (not ONLY or any(t in k for t in ONLY))]:
        open('_build.html','w').write(html)
        pg=b.new_page(viewport={'width':w,'height':h}); pg.goto('file://'+os.path.abspath('_build.html')); pg.wait_for_timeout(250)
        pg.screenshot(path=f'{B}/{path}',omit_background=html.endswith('<!--T-->'))
        pg.close(); print('made',path)
    b.close()
# (monogram retired)
if False: open(B+'/logo/monogram-gold.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><title>DOJ Victims</title><svg x="170" y="110" width="660" height="620" viewBox="{dvb}" overflow="visible"><path fill="#E2C887" d="{dpath}"/></svg><svg x="455" y="770" width="90" height="90" viewBox="0 0 24 24"><path fill="#C9A961" d="M12 1.5l3.09 7.26 7.86.69-5.96 5.2 1.78 7.7L12 18.27 5.23 22.35l1.78-7.7-5.96-5.2 7.86-.69z"/></svg></svg>\n')
