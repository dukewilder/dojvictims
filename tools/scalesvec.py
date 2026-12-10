import numpy as np, potrace, sys
from PIL import Image
im=Image.open('/home/claude/dojvictims/brand/logo/scales-gold-transparent.png'); a=np.asarray(im)[...,3]>128
H,W=a.shape
bm=potrace.Bitmap(~a); path=bm.trace(turdsize=20,alphamax=1.0,opticurve=True,opttolerance=0.2)
parts=[]
for c in path:
    s=c.start_point; d=[f"M{s.x:.1f},{s.y:.1f}"]
    for seg in c.segments:
        if seg.is_corner: d.append(f"L{seg.c.x:.1f},{seg.c.y:.1f}L{seg.end_point.x:.1f},{seg.end_point.y:.1f}")
        else: d.append(f"C{seg.c1.x:.1f},{seg.c1.y:.1f} {seg.c2.x:.1f},{seg.c2.y:.1f} {seg.end_point.x:.1f},{seg.end_point.y:.1f}")
    d.append('Z'); parts.append(''.join(d))
D=''.join(parts)
open('scales-path.txt','w').write(f"0 0 {W} {H}\n"+D)
B='/home/claude/dojvictims/brand/logo/'
for name,col in [('gold','#C9A961'),('navy','#0B1530')]:
    open(B+f'scales-{name}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><title>DOJ Victims</title><path fill="{col}" fill-rule="evenodd" d="{D}"/></svg>\n')
S=1000; sw=720; sh=sw*H/W; x=(S-sw)/2; y=(S-sh)/2-10
open('/home/claude/dojvictims/img/icon.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}"><title>DOJ Victims</title><rect width="{S}" height="{S}" fill="#0B1530"/><svg x="{x:.0f}" y="{y:.0f}" width="{sw}" height="{sh:.0f}" viewBox="0 0 {W} {H}"><path fill="#C9A961" fill-rule="evenodd" d="{D}"/></svg></svg>\n')
sw2=780; sh2=sw2*H/W; x2=(S-sw2)/2; y2=(S-sh2)/2
open('icon-small.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}"><rect width="{S}" height="{S}" fill="#0B1530"/><svg x="{x2:.0f}" y="{y2:.0f}" width="{sw2}" height="{sh2:.0f}" viewBox="0 0 {W} {H}"><path fill="#D8BC77" stroke="#D8BC77" stroke-width="16" stroke-linejoin="round" fill-rule="evenodd" d="{D}"/></svg></svg>\n')
