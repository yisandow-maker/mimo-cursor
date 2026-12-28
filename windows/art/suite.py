"""Render all 17 Windows roles for the Mimo Live wand or plush rabbit, then verify four native sizes and a fixed hotspot for every step."""
from teaser import make,ink,gold,warm
from pointers import *
from math import pi,sin,cos
import shutil
import fetch
rates={0:3,2:3,3:3,14:4}
def file(i):return roles[i]+('.ani' if i in rates else '.cur')
def render(i,k):
    if i in (0,5,14):
        j=(0,5,14).index(i)
        return make(j,k/24),[(20,20),(64,64),(44,12)][j]
    if i in (4,8,9,10,11,12,13):
        b,x,y=pointer(i,False,k)
        return b,(x,y)
    if i==6:
        im,x,y=pointer(6,False,0,True)
        return im,(x,y)
    b=Image.new('RGBA',(256,256));d=ImageDraw.Draw(b)
    def circle(x,y,r,c):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    def disc(x,y,r,col):
        circle(x,y,r+8,'white');circle(x,y,r,ink);circle(x,y,r-9,col)
    def spinner(x,y,r):
        for j in range(12):
            theta=(j/12+k/24)*2*pi
            tint=(255,196,65) if j>=9 else (111+12*j,83+10*j,61+2*j)
            circle(x+cos(theta)*r,y+sin(theta)*r,r*(.101+j*.0085),tint)
    if i==3:
        disc(128,128,108,ink)
        spinner(128,128,82)
        d.polygon([(79,119),(84,76),(111,100),(144,100),(172,76),(177,119)],fill='#fffaf1')
        d.ellipse((79,97,177,175),fill='#fffaf1')
        for x in [109,147]:circle(x,132,12,ink);circle(x,132,6,gold)
        return b,(64,64)
    # Use the same grip and fixed brass tip as the normal wand.
    def ln(x,y,u,v,width,col):
        d.line((x,y,u,v),fill=col,width=width)
        for a,z in [(x,y),(u,v)]:circle(a,z,width/2,col)
    for col,w in [('white',34),(ink,20)]:
        ln(44,44,173,219,w,col)
    for col,w in [('white',54),(ink,39),(warm,20)]:
        ln(139,174,183,226,w,col)
    ln(142,178,149,187,19,gold)
    disc(44,44,32,gold);circle(36,36,6,'#fffddd')
    x,y=183,74
    if i==2:
        disc(x,y,64,ink);spinner(x,y,44)
    if i==1:
        disc(x,y,61,gold)
        d.text((x,y-6),'?',font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',108),anchor='mm',fill=ink)
    if i==7:
        disc(x,y,62,'#ee584a');circle(x,y,34,'white')
        ln(x-30,y-31,x+30,y+31,19,'#ee584a')
    if i==15:
        d.polygon([(129,71),(237,71),(183,158)],fill='white')
        d.polygon([(132,68),(234,68),(183,146)],fill=ink)
        disc(x,62,51,warm);circle(x,62,19,ink)
    if i==16:
        disc(x,y,62,gold);circle(x,y-16,18,ink)
        d.pieslice((x-32,y+8,x+32,y+57),180,360,fill=ink)
    return b,(20,20)
def build(dog=False):
    name='Fetch' if dog else 'Live'
    folder=work/name
    folder.mkdir(exist_ok=True)
    if dog:
        head=fetch.portrait()
    checks=[];pictures={};md=[];anchors=[]
    for ix in range(17):
        frames=[];raw=[];hot=set()
        for j in range(24 if ix in rates else 1):
            if not dog:pic,(x,y)=render(ix,j)
            elif ix in (4,6,8,9,10,11,12,13):
                pic,x,y=pointer(ix,4,j,ix==6,head)
            else:pic,(x,y)=fetch.render(ix,j,head)
            hot.add((x,y));raw.append(pic)
            frames.append(cur(pic,x,y,solid=True))
        assert len(hot)==1
        if len(frames)>1:assert len(set(frames))>=10,(ix,len(set(frames)))
        p=folder/file(ix)
        p.write_bytes(ani(frames,rates[ix]) if ix in rates else frames[0])
        if dog and ix in (0,14):
            (work/('Plush.cur' if ix==0 else 'DogLink.cur')).write_bytes(frames[0])
        pictures[ix]=[resize(v,74) for v in raw]

        for j,v in enumerate(raw):
            resize(v,32).save(work/(name.lower()+'%d-%d.png'%(ix,j)))
        checks.append((p,x,y));anchors.append((x,y))
        md.append(f'{labels[ix]}  {file(ix)}  {len(frames)} 帧  热点 {round(x/4)}, {round(y/4)}')
    for a,j in [('Wand.ani',0),('Text.cur',5),('Link.ani',14)]:
        if not dog:assert (out/'指针'/a).read_bytes()==(folder/file(j)).read_bytes()
    check(checks)
    (base/'_control'/'cursors.txt').replace(base/'_control'/(name+'-hotspots.txt'))
    (work/(name+'-index.txt')).write_text('\n'.join(md),encoding='utf-8')
    (work/(name+'-xy.bin')).write_bytes(bytes(v for p in anchors for v in p))
    with zipfile.ZipFile(work/(name+'.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for p,_,_ in checks:z.write(p,p.name)
    # Show one full loop of the animated primary roles in real timing.
    gif=[]
    for t in range(96):
        page=Image.new('RGB',(792,435),'#f7f6f3');d=ImageDraw.Draw(page)
        font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
        for row,group in enumerate([[0,2,3,5,14],[1,4,6,7,15,16],[8,9,10,11,12,13]]):
            for j,ix in enumerate(group):
                x=round((j+.5)*768/len(group))+12;y=row*140+14
                seq=pictures[ix];im=seq[(t*3//rates.get(ix,3))%len(seq)]
                page.paste(im,(x-37,y+6),im)
                label={10:'左上至右下',11:'右上至左下',8:'垂直缩放',9:'水平缩放',13:'候选选择'}.get(ix,labels[ix])
                d.text((x,y+104),label,font=font,anchor='mm',fill=ink)
            if row<2:d.line((28,y+134,764,y+134),fill='#e6e2dc')
        gif.append(page)
    gif[0].save(work/(name+'-gallery.png' if dog else 'gallery.png'))
    gif[0].save(out/'预览'/('Mimo-'+name+'.gif'),save_all=True,append_images=gif[1:],duration=50,loop=0,disposal=1)
if __name__=='__main__':
    fetch.bunny(320,-18,.4).save(work/'plush.png')
    build()
    build(dog=True)
