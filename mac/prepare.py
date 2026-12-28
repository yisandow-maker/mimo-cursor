"""Refresh the common Mac cursor guide and shared wand and plush tools. Pet art is read directly from pets/."""
import io,plistlib,sys
from pathlib import Path
from math import sin,pi
from PIL import Image
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'windows/art'))
from pointers import pointer,resize
from fetch import portrait,render
from plush import bunny
from guide import build
from suite import render as wand
dest=root/'Resources'
build(dest)
if '--guide-only' in sys.argv:
    sys.exit(0)
head=portrait()
roles={0:['Arrow','ArrowS'],1:[40],2:[4],3:['Wait'],4:[7,8,20,41],5:['IBeam','IBeamS','IBeamXOR',26],
       7:[3],8:[21,22,23,31,32,36],9:[17,18,19,27,28,38],10:[33,34,35],11:[29,30,37],
       12:['Move'],14:[13]}

def build_theme(dog):
    ids={}
    charms=Image.new('RGBA',(384,1024))
    for ix,keys in roles.items():
        frames=[]
        count=24 if ix in (0,2,3,14) else 1
        for j in range(count):
            if not dog:
                im,(x,y)=wand(ix,j)
            elif ix in (4,8,9,10,11,12):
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
                if dog and ix==0:charm=bunny(64,-16+11*sin(t),sin(t-.7),True)
                if dog and ix==5:
                    # A bone below the system I-beam, never a second I-beam.
                    charm=Image.new('RGBA',(64,64))
                    charm.paste(resize(frames[0],100).crop((20,5,80,23)),(2,23))
                charms.paste(charm,(64*(j%6),block*256+64*(j//6)))
    charms.save(dest/('charms.png' if dog else 'toys.png'))
    name='Plush' if dog else 'Mimo'
    cape=dict(Author='Mimo',CapeName='Mimo · Plush' if dog else 'Mimo · Feather',CapeVersion=1.,Cloud=False,Cursors=ids,
              HiDPI=True,Identifier='local.mimo.plush' if dog else 'local.mimo.feather',MinimumVersion=2.,Version=2.)
    (dest/(name+'.cape')).write_bytes(plistlib.dumps(cape,sort_keys=False))

build_theme(False)
build_theme(True)
