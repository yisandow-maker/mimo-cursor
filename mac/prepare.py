"""Refresh the checked-in Mac artwork after running the Windows art build."""
import io,plistlib,sys,shutil
from pathlib import Path
from math import sin,pi
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'windows/art'))
from pointers import work,pointer,resize
from fetch import portrait,render
from plush import bunny
dest=root/'Resources'
def load(name):
    return Image.open(work/(name+'.png')).convert('RGBA')
def check(im,count):
    assert im.size==(1536,count//12*128)
    for i in range(count):
        x,y=128*(i%12),128*(i//12)
        assert im.crop((x,y,x+128,y+128)).getbbox(),i

# The first 360 cells are the Windows dog. The following strips are the
# 48-frame turn, 48-frame tug, 60-frame leap and two mirrored text rows.
sheet=Image.new('RGBA',(1536,45*128))
for name,row,start,count in [('schnauzer',0,0,30),('turn',30,0,4),('tug',34,0,4),
                              ('pounce',38,20,5),('facing',43,8,2)]:
    sheet.paste(load(name).crop((0,128*start,1536,128*(start+count))),(0,128*row))
check(sheet,540)
sheet.save(dest/'dog.png',optimize=True)
check(load('paw-schnauzer'),240)
shutil.copyfile(work/'paw-schnauzer.png',dest/'dog-paw.png')
head=portrait()
roles={0:['Arrow','ArrowS'],1:[40],2:[4],3:['Wait'],4:[7,8,20,41],5:['IBeam','IBeamS','IBeamXOR',26],
       7:[3],8:[21,22,23,31,32,36],9:[17,18,19,27,28,38],10:[33,34,35],11:[29,30,37],
       12:['Move'],14:[13]}

ids={}
charms=Image.new('RGBA',(384,1024))
for ix,keys in roles.items():
    frames=[]
    count=24 if ix in (0,2,3,14) else 1
    for j in range(count):
        if ix in (4,8,9,10,11,12):
            im,x,y=pointer(ix,4,j,False,head)
        else:
            im,(x,y)=render(ix,j,head)
        frames.append(im)
    reps=[]
    for size in [32,64]:
        strip=Image.new('RGBA',(size,size*count))
        for j,im in enumerate(frames):
            strip.paste(resize(im,size),(0,j*size))
        stream=io.BytesIO()
        strip.save(stream,format='PNG')
        reps.append(stream.getvalue())
    role=dict(FrameCount=count,FrameDuration=(1/15 if ix==14 else .05) if count>1 else 1.,
              HotSpotX=x/4.,HotSpotY=y/4.,PointsHigh=32.,PointsWide=32.,Representations=reps)
    for key in keys:
        prefix='com.apple.cursor.' if isinstance(key,int) else 'com.apple.coregraphics.'
        ids[prefix+str(key)]=role
    if ix in (0,5,14,3):
        block=(0,5,14,3).index(ix)
        for j in range(24):
            t=pi*j/12
            charm=resize(frames[j%count],64)
            if ix==0:charm=bunny(64,-16+11*sin(t),sin(t-.7),True)
            if ix==5:
                # A bone below the system I-beam, never a second I-beam.
                charm=Image.new('RGBA',(64,64))
                charm.paste(resize(frames[0],100).crop((20,5,80,23)),(2,23))
            charms.paste(charm,(64*(j%6),block*256+64*(j//6)))
charms.save(dest/'charms.png')
cape=dict(Author='Mimo',CapeName='Mimo · Plush',CapeVersion=1.,Cloud=False,Cursors=ids,
          HiDPI=True,Identifier='local.mimo.plush',MinimumVersion=2.,Version=2.)
(dest/'Plush.cape').write_bytes(plistlib.dumps(cape,sort_keys=False))
icon=Image.new('RGBA',(1024,1024))
d=ImageDraw.Draw(icon)
d.rounded_rectangle((68,68,956,956),radius=204,fill='#a9d9cb')
icon.alpha_composite(resize(head,920),(52,52))
icon.alpha_composite(bunny(490,-25),(555,518))
icon.save(dest/'Pup.icns',format='ICNS')
bar=Image.new('RGBA',(160,144))
d=ImageDraw.Draw(bar)
for x in (37,123):d.ellipse((x-28,12,x+28,79),fill='black')
d.rounded_rectangle((28,17,132,132),radius=47,fill='black')
for x in (57,103):d.ellipse((x-8,50,x+8,68),fill='#00000000')
d.ellipse((44,75,116,122),fill='#00000000')
d.ellipse((65,75,95,95),fill='black')
bar.resize((40,36),Image.Resampling.LANCZOS).save(dest/'pup-bar.png')
print('Checked 540 dog frames, 240 text frames,',len(ids),'cursor mappings.')
