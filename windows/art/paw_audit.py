"""Verify rendered contact, non-obstruction of the hotspot, and old/new spacing for the Windows text companion."""
from textpaw import *
from pathlib import Path
import math
def radius(im,origin):
    pts=[]
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x,y))[3]>128:
                pts.append(math.hypot(origin[0]+x,origin[1]+y))
    return min(pts)
report=[]
def rnd(v):return int(v+.5)
import json
pets = json.loads((work/'catalog.json').read_text(encoding='utf8'))['pets']
for index,pet in enumerate(pets):
    filename=pet['id']
    atlas=Image.open(work/f'paw-{index}.png')
    orig=Image.open(work/f'body-{index}.png')
    for i in range(240):
        b=frame(atlas,i).getchannel('A').point(lambda a:255 if a>120 else 0).getbbox()
        assert min(b[0],b[1],128-b[2],128-b[3])>0,(filename,i,b)
    old=radius(frame(orig,36).resize((68,68)),(23,12))
    new=radius(frame(atlas,0).resize((68,68)),(-4,-13))
    assert new<old*.65
    report.append(f'{filename} 68px cat + 32px IBeam, nearest opaque point to text hotspot {old:.1f}px -> {new:.1f}px')
    for bottom in [False, True]:
        for k in [44,85,98]:
            im=frame(atlas,k+120*bottom)
            for n in [52,68,84,104,128,160]:
                pic=im.resize((n,n))
                ix=rnd(17*n/128)
                iy=rnd((100 if bottom else 44)*n/128)
                assert pic.getpixel((ix,iy))[3]>=225
                for edge in [32,40,48,64,80,96]:
                    for mirror in (0,1):
                        anchor=n-1-rnd(111*n/128) if mirror else ix
                        X=anchor+(rnd(3*edge/32) if mirror else -rnd(5*edge/32))
                        Y=iy+(1 if bottom else -1)*max(rnd(10*edge/32),rnd(n*pet['clearance']/1000))
                        contact=Y+(-1 if bottom else 1)*rnd(10*edge/32)
                        assert pic.getpixel((anchor,contact))[3]>=180,(filename,bottom,k,n,edge,mirror,'missed tip')
                        if 0<=X<n and 0<=Y<n:assert pic.getpixel((X,Y))[3]<80,(filename,bottom,k,n,edge,mirror)
report.append(f'{432*len(pets)} contact checks and {240*len(pets)} paw bounds passed.')
print('\n'.join(report))
(work.parents[1]/'_control'/'paw-check.txt').write_text('\n'.join(report),encoding='utf8')
