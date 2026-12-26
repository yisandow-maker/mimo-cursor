"""Bake Silver's standard motions, two idle scenes, I-beam paws and standalone cursor scheme."""
import sys,zipfile
from PIL import Image,ImageDraw,ImageFont
from draw import pose,work,out
from silver import special
from textpaw import pose as pat,frame
from mimo_version import VERSION

def sprite(i):
    row,f=divmod(i,12)
    if row<16:return pose(row,f,3)
    if row<24:return pose(1+(row-16)//4,((row%4)*12+f)/4,3)
    return special(row,f)

def sheet(name,count,make):
    atlas=Image.new('RGBA',(1536,128*(count//12)))
    for i in range(count):
        pic=make(i)
        x,y,X,Y=pic.getchannel('A').point(lambda v:255 if v>120 else 0).getbbox()
        assert min(x,y,128-X,128-Y)>0,(name,i,x,y,X,Y)
        atlas.paste(pic,(i%12*128,i//12*128))
    atlas.save(work/(name+'.png'))
    return atlas

def cursors(cat,skin=3):
    name,previous,target=('Silver','trio','four') if skin==3 else ('Schnauzer','four','five')
    import pointers as p
    from ears import anchor
    p.sheets[2:]=[Image.open(work/'ragdoll-smooth.png')]
    if skin==4:p.sheets.append(Image.open(work/'silver.png'))
    p.sheets.append(cat)
    data=bytes(v for row in range(16) for i in range(12) for v in anchor(row,i,skin))
    (work/f'ears-{target}.bin').write_bytes((work/f'ears-{previous}.bin').read_bytes()+data)
    dest=work/name
    dest.mkdir(exist_ok=True)
    files=[]
    with zipfile.ZipFile(work/f'themes-{target}.zip','w',zipfile.ZIP_DEFLATED) as z:
        with zipfile.ZipFile(work/f'themes-{previous}.zip') as old:
            for k in old.namelist():z.writestr(k,old.read(k))
        for i,role in enumerate(p.roles):
            n,rate={0:(12,12),2:(8,5),3:(8,5),14:(6,9)}.get(i,(1,0))
            frames=[]
            for j in range(n):
                pic,x,y=p.pointer(i,skin,j)
                frames.append(p.cur(pic,x,y,solid=True))
            path=dest/(role+('.ani' if rate else '.cur'))
            path.write_bytes(p.ani(frames,rate) if rate else frames[0])
            files.append((path,x,y))
            z.write(path,name+'/'+path.name)
    p.check(files)
    frame(cat,36).save(work/(name.lower()+'.ico'),sizes=[(s,s) for s in (16,24,32,48,64,128)],bitmap_format='bmp')

def review():
    page=Image.new('RGB',(768,5*128),'#eef0f4')
    for j,i in enumerate([0,16,27,36,50,72,102,110,124,139,150,156,174,185,295,300,288,290,291,292,294,299,301,303,306,311,314,317,319,321]):
        p=sprite(i)
        page.paste(p,(128*(j%6),128*(j//6)),p)
    page.save(work/'silver-review.png')

def preview(cat,paw):
    frames=[]
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',16)
    for j in range(120):
        page=Image.new('RGB',(600,218),'#f2efe8')
        d=ImageDraw.Draw(page)
        for col,label in enumerate(('扒拉文字指针','猫碗举爪','舔鸡腿')):
            x=col*200
            if col:d.rectangle((x,0,x+199,217),('#e2eff0','#ebe6f6')[col-1])
            d.text((x+100,190),label,font=font,fill='#343442',anchor='mm')
            if col==0:
                pic=frame(paw,j)
                d.line((x+35,27,x+35,64),'#363443',3)
                for y in (27,64):d.line((x+29,y,x+41,y),'#363443',3)
                d.ellipse((x+38,61,x+43,66),'#ffb842')
            else:
                if j<16:row,k=25+col,j*12//16
                elif j<112:row,k=23+col,((j-16)//4)%12
                else:row,k=27+col,round((j-112)*11/7)
                pic=frame(cat,row*12+k)
            pic=pic.resize((176,176),Image.Resampling.LANCZOS)
            page.paste(pic,(x+12,6),pic)
        frames.append(page)
    frames[0].save(out/'预览'/f'Mimo-Silver-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=40,loop=0,disposal=1)

if __name__=='__main__':
    review()
    if '--review' not in sys.argv:
        cat=sheet('silver',360,sprite)
        paw=sheet('paw-silver',240,lambda i:pat(3,i>=120,i%120))
        cursors(cat)
        preview(cat,paw)
