"""Repaint one trusted pet from its own art/ directory. By default compare, never overwrite."""
import argparse
import sys
from pathlib import Path

from PIL import Image
import draw
import ears
import pointers
import textpaw
import tray

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core.catalog import POSES


def render(folder, publish):
    # A fresh process gets one painter directory. Never import a sibling pet.
    sys.path.insert(0, str(folder / 'art'))
    import painter
    index = painter.style
    target = folder if publish else draw.work / 'paint' / folder.name
    for name in ('sprites','icons','cursors','actions'):
        (target/name).mkdir(parents=True,exist_ok=True)

    def strip(key, count, fn, area='sprites'):
        image = Image.new('RGBA',(1536,128*(count//12)))
        for i in range(count):
            frame = fn(i)
            assert frame.size == (128,128) and frame.getbbox(), (key,i)
            image.paste(frame,(i%12*128,i//12*128))
        path = Path(area)/(key+'.png')
        image.save(target/path)
        if not publish:
            with Image.open(folder/path) as old:
                assert image.tobytes() == old.convert('RGBA').tobytes(), path
        return image

    def pose(row,k):
        return draw.pose(row,k,index)

    body = Image.new('RGBA',(1536,2048))
    for row,key in enumerate(POSES[:16]):
        body.paste(strip(key,12,lambda k:pose(row,k)),(0,128*row))
    for row,key in enumerate(POSES[16:],1):
        strip(key,48,lambda k:pose(row,k/4))
    strip('strides',144,lambda k:draw.pose(1,(k%48)/4,index,walk_length=(4.8,9,13.5)[k//48]))
    strip('mirrored',24,lambda k:draw.pose((6,14)[k//12],k%12,index,True))
    strip('pounce',60,lambda k:pose(18,k) if 0<k<59 else pose(0,0))
    strip('paw',240,lambda k:textpaw.pose(index,k>=120,k%120))
    painter.extras(strip)

    # Keep native icon sizes, anchor table and all cursor roles with the same artwork.
    face = tray.portrait(index)
    face.save(target/'icons/tray.ico',sizes=[(n,n) for n in tray.SIZES],bitmap_format='bmp')
    face.resize((40,40),Image.Resampling.LANCZOS).save(target/'icons/tray.png')
    if (folder/'icons/app.ico').exists():
        textpaw.frame(body,36).save(target/'icons/app.ico',sizes=[(n,n) for n in (16,24,32,48,64,128)],bitmap_format='bmp')
    pointers.sheets=[None]*index+[body]
    data=bytes(v for r in range(16) for i in range(12) for v in ears.anchor(r,i,index))
    (target/'cursors/ears.bin').write_bytes(data)
    for i,role in enumerate(pointers.roles):
        n,rate={0:(12,12),2:(8,5),3:(8,5),14:(6,9)}.get(i,(1,0))
        frames=[pointers.cur(*pointers.pointer(i,index,j),solid=index>=2) for j in range(n)]
        path=target/'cursors'/(role+('.ani' if rate else '.cur'))
        path.write_bytes(pointers.ani(frames,rate) if rate else frames[0])
    if not publish:
        for area in ('cursors','icons'):
            for path in (target/area).iterdir():
                assert path.read_bytes()==(folder/area/path.name).read_bytes(),path
    print('Published' if publish else 'Verified', folder.name, target)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pet')
    parser.add_argument('--write',action='store_true',help='update this pet in place')
    args = parser.parse_args()
    folder=(ROOT/'pets'/args.pet).resolve()
    if folder.parent!=ROOT/'pets' or not (folder/'art/painter.py').is_file():
        parser.error('Expected a single pet folder with an art/painter.py')
    render(folder,args.write)
