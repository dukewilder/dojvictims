from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
F='node_modules/@fontsource/'
def run(font,text,scale,x0,y0,track=0):
    f=TTFont(font); upm=f['head'].unitsPerEm; gs=f.getGlyphSet(); cmap=f.getBestCmap(); hm=f['hmtx']
    k=scale*1000/upm; pen=SVGPathPen(gs); bp=BoundsPen(gs); x=x0
    for ch in text:
        g=cmap[ord(ch)]; t=(k,0,0,-k,x,y0)
        gs[g].draw(TransformPen(pen,t)); gs[g].draw(TransformPen(bp,t))
        x+=hm[g][0]*k+track*1000
    return pen.getCommands(),bp.bounds,x
# script "Doj" at 1.5em, baseline raised .04em; VICTIMS caps at 1em with .18em tracking, .1em after the script
sd,sb,_=run(F+'great-vibes/files/great-vibes-latin-400-normal.woff','Doj',1.5,0,-40)
vx=sb[2]+100
vd,vb,end=run(F+'cormorant-garamond/files/cormorant-garamond-latin-700-normal.woff','VICTIMS',1.0,vx,0,track=.18)
x0=min(sb[0],vb[0]); y0=min(sb[1],vb[1]); x1=max(sb[2],vb[2]); y1=max(sb[3],vb[3]); pad=20
vbx=f"{x0-pad:.0f} {y0-pad:.0f} {x1-x0+2*pad:.0f} {y1-y0+2*pad:.0f}"
open('wm-paths.txt','w').write(vbx+'\n'+sd+'\n'+vd)
for name,script,caps in [('gold','#C9A961','#C9A961'),('navy','#0B1530','#0B1530'),('ivory','#F1EADB','#F1EADB'),('gold-on-light','#8C6E2F','#8C6E2F')]:
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vbx}"><title>DOJ Victims</title><path fill="{script}" d="{sd}"/><path fill="{caps}" d="{vd}"/></svg>\n'
    open(f'/home/claude/dojvictims/brand/logo/wordmark-{name}.svg','w').write(svg)
print(vbx)
