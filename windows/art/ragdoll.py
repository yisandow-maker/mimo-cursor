"""Build the third skin, text paw, box trick, desktop preview and matching Windows scheme."""
from mimo_version import VERSION
import draw as r, textpaw as paw, pointers as p, plume
from draw import work,out,base
from PIL import Image,ImageDraw
import sys,zipfile
def pose(i):
    row,f=divmod(i,12)
    if row<16:return r.pose(row,f,2)
    if row<24:return r.pose(1+(row-16)//4,((row%4)*12+f)/4,2)
    return plume.carton(f)
def test():
    im=Image.new('RGB',(768,384),'#efeeea')
    for j,k in enumerate([0,15,27,36,52,72,101,139,150,156,174,185,288,291,294,300,344,398]):
        pic=pose(k) if k<300 else paw.pose(2,False,k-300)
        im.paste(pic,(128*(j%6),128*(j//6)),pic)
    im.save(work/'rag-test.png')
def build():
    for name,n,fn in [('ragdoll-smooth',300,pose),('paw-ragdoll',240,lambda i:paw.pose(2,i>=120,i%120))]:
        if name=="ragdoll-smooth" and "paw" in sys.argv:continue
        im=Image.new('RGBA',(1536,128*(n//12)))
        for i in range(n):
            f=fn(i)
            a=f.getchannel('A').point(lambda x:255 if x>=120 else 0)
            x,y,z,w=a.getbbox()
            if min(x,y,128-z,128-w)<1:print('edge',name,i,x,y,z,w)
            im.paste(f,(128*(i%12),128*(i//12)))
        im.save(work/(name+'.png'))
def scheme():
    p.sheets.append(Image.open(work/'ragdoll-smooth.png'))
    from ears import anchor
    data=bytes(v for row in range(16) for i in range(12) for v in anchor(row,i,2))
    (work/'ears-trio.bin').write_bytes((work/'ears.bin').read_bytes()+data)
    dest=work/'Ragdoll';dest.mkdir(exist_ok=True)
    files=[]
    with zipfile.ZipFile(work/'themes-trio.zip','w',zipfile.ZIP_DEFLATED) as z:
        with zipfile.ZipFile(work/'themes.zip') as old:
            for k in old.namelist():z.writestr(k,old.read(k))
        for i,role in enumerate(p.roles):
            n,rate={0:(12,12),2:(8,5),3:(8,5),14:(6,9)}.get(i,(1,0))
            frames=[]
            for j in range(n):
                pic,x,y=p.pointer(i,2,j)
                frames.append(p.cur(pic,x,y,solid=True))
            path=dest/(role+('.ani' if rate else '.cur'))
            path.write_bytes(p.ani(frames,rate) if rate else frames[0])
            files.append((path,x,y));z.write(path,'Ragdoll/'+path.name)
    p.check(files)
    paw.frame(p.sheets[2],36).save(work/'ragdoll.ico',sizes=[(s,s) for s in (16,24,32,48,64,128)],bitmap_format='bmp')
def preview():
    cat=Image.open(work/'ragdoll-smooth.png')
    pet=Image.open(work/'paw-ragdoll.png')
    tip=p.resize(Image.open(work/'live5-0.png'),64)
    frames=[]
    for i in range(120):
        im=Image.new('RGB',(594,184),'#f6f3ed')
        d=ImageDraw.Draw(im)
        d.rectangle((198,0,395,183),'#394347')
        d.rectangle((396,0,593,183),'#dbe4d9')
        ix=i//4 if i<48 else 192+((i-48)*3)%48 if i<80 else 36+((i-80)//4)%12
        t=i*50
        k=24+(t-500)//30 if 500<=t<1940 else 72+(t-3500)//30 if 3500<=t<4940 else (i//2)%24
        for pic,x,y in [(paw.frame(cat,ix),22,8),(paw.frame(pet,k),215,12),(paw.frame(cat,288+(i//4)%12),416,12)]:
            a=p.resize(pic,156)
            im.paste(a,(x,y),a)
        im.paste(tip,(194,14),tip)
        frames.append(im)
    frames[22].save(work/'rag-preview.png')
    frames[0].save(out/'预览'/f'Mimo-Ragdoll-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=50,loop=0,disposal=1)
if __name__=='__main__':
    test()
    if 'preview' in sys.argv:preview()
    elif 'test' not in sys.argv:
        build();scheme();preview()
