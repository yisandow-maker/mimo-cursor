"""Draw a high-contrast cat teaser with a fixed brass bead as hotspot and encode four Windows sizes."""
from pointers import *
from draw import path
from PIL import ImageFilter
K=16
asset=Image.new('RGBA',(32*K,32*K))
d=ImageDraw.Draw(asset)
ink='#211d26'; gold='#ffbf39'; cream='#fffdf6'
def pts(v):return [(round(x*K),round(y*K)) for x,y in v]
def spot(c,r,x,y):d.ellipse(tuple(t*K for t in (x-r,y-r,x+r,y+r)),fill=c)
def line(c,w,*p):
    a=path(*p) if len(p)>4 else (p[:2],p[2:])
    d.line(pts(a),fill=c,width=round(K*w),joint='curve')
    for x,y in [a[0],a[-1]]:spot(c,w/2,x,y)
def shape(c,*p):d.polygon(pts(path(*p)),fill=c)
# A springy cord, two feather barbs and a wrapped handle. Keep the bead clear.
line(ink,1.55,6,6,13,7.3,12.2,2.0,18.5,5.6)
line(ink,2.65,5,5,24,27)
line(ink,4.9,18.6,20.7,25.2,28)
line('#dd7450',2.5,18.6,20.7,25.2,28)
line(gold,2.4,19,21.2,20.1,22.5)
line(gold,1.6,24.7,27.4,25.2,28)
shape(ink,16.5,5.3,20,.4,26,2.2,30.75,3.9,28.2,8.5,21.5,11.5,16.5,5.3)
shape('#ff7859',18,5.5,22,2.1,24,3.4,28.8,4.4,26,7.6,21,8.3,18,5.5)
shape(ink,17,5,25,5.5,29.2,11.3,29.2,17.1,23.6,16.8,16.6,12.9,17,5)
shape('#ed5e54',18.5,6.8,24.7,7.4,27.2,12.6,27.8,15.5,22.9,14,19,12,18.5,6.8)
line(ink,.85,17,5.4,21,7.2,22,9.4,24.8,12.1)
spot(ink,2.55,17.5,5.4);spot(gold,1.36,17.5,5.4)
spot(ink,4.0,5.5,5.5);spot(gold,2.7,5.5,5.5);spot('#fff6ce',.84,4.65,4.45)
mask=asset.getchannel('A').resize((256,256)).filter(ImageFilter.MaxFilter(17))
edge=Image.new('RGBA',asset.size,'#ffffff');edge.putalpha(mask.resize(asset.size))
edge.alpha_composite(asset)
edge.save(work/'wand.png')
resize(edge,32).save(work/'wand32.png')
file=out/'指针'/'Wand.cur'
file.write_bytes(cur(edge,20,20,solid=True))
check([(file,20,20)])
from draw import pose
# Re-evaluate the legs, spine, head and tail at quarter-frame intervals.
for g,name in enumerate(['ink','ginger']):
    sheet=Image.new('RGBA',(1536,3072))
    sheet.paste(sheets[g])
    for r in (1,2):
        for phase in range(48):
            frame=pose(r,phase/4,g)
            assert frame.getchannel('A').getbbox()
            sheet.paste(frame,(128*(phase%12),128*(16+(r-1)*4+phase//12)))
    sheet.save(work/(name+'-smooth.png'))
