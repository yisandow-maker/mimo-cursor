"""Render 17 cursor roles from the Mimo animation, encode CUR and RIFF ACON, and verify Windows loading and hotspots."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,struct,ctypes,zipfile,sys
from ctypes import wintypes as W
from draw import work,out,base
from struct import pack
roles='Arrow Help AppStarting Wait Crosshair IBeam NWPen No SizeNS SizeWE SizeNWSE SizeNESW SizeAll UpArrow Hand Pin Person'.split()
labels='正常选择 帮助选择 后台工作 忙 精确选择 文本选择 手写 不可用 垂直调整 水平调整 对角调整1 对角调整2 移动 候选 链接选择 位置选择 人员选择'.split()
sheets=[Image.open(work/n).convert('RGBA') for n in ('ink.png','ginger.png')]
def spr(g,r,f):
    return sheets[g].crop((f*128,r*128,f*128+128,r*128+128))
def resize(im,n):return im.resize((n,n),Image.Resampling.LANCZOS)
def icon(g):
    pic=spr(g,3,0).crop((17,22,72,77))
    canvas=Image.new('RGBA',(64,64))
    canvas.alpha_composite(pic,(3,5))
    return canvas
def ear(pic,left=17,top=0):
    a=pic.getchannel('A')
    for y in range(top,100):
        xs=[x for x in range(left,46) if a.getpixel((x,y))>172]
        if xs:return (sum(xs)//len(xs),y)
    raise ValueError('No tip')
def pointer(ix,g,f,live=False,portrait=None):
    n=128
    im=Image.new('RGBA',(n,n));d=ImageDraw.Draw(im)
    ink='#19171d';white='#fffefa';gold='#ffcb55' if not g else '#ffc576'
    def circ(x,y,r,col,width=0):
        box=(x-r,y-r,x+r,y+r)
        if width:d.ellipse(box,outline=col,width=width)
        else:d.ellipse(box,fill=col)
    def line(p,w,c):
        d.line(p,fill=c,width=w,joint='curve')
        for x,y in p:circ(x,y,w/2,c)
    def standard(p,w=7):
        line(p,w+7,white);line(p,w,ink)
    def badge(x,y,r=20):
        circ(x,y,r+3,white);circ(x,y,r,ink);circ(x,y,r-4,gold)
    def head(x,y,r):
        if portrait is not None:
            im.alpha_composite(resize(portrait,r*2),(x-r,y-r))
            return
        if g>=2:
            m=spr(g,3,0).crop((12,24,77,89))
            im.alpha_composite(resize(m,r*2),(x-r,y-r))
            return
        m=Image.new('RGBA',(64,64))
        k=ImageDraw.Draw(m)
        p=[(6,32),(5,4),(22,17),(41,17),(58,4),(57,35)]
        for b,c in [(4,white),(0,'#f59842' if g else '#0c0b11')]:
            k.polygon(p,c);k.line(p,c,2*b+1,joint='curve')
            k.ellipse((6-b,15-b,57+b,56+b),fill=c)
            if b:p=[(6,32),(5,4),(22,17),(41,17),(58,4),(57,35)]
        for q in [21,42]:
            k.ellipse((q-7,28,q+7,42),fill=white if g else gold)
            k.ellipse((q-4,31,q+4,39),fill=ink)
        im.alpha_composite(resize(m,r*2),(x-r,y-r))
    if ix in (0,1,2,3,7,14,15,16):
        r={3:4,14:8}.get(ix,0)
        if ix==14:f=[0,1,2,2,1,0][f]
        p=spr(g,r,f)
        x,y=ear(p,4 if g>=3 else 17)
        sc=1.02 if ix in (0,3) else .94
        if ix==14:sc=.87
        hx,hy=(18,7) if ix!=14 else (28,7)
        ox=hx-round(x*sc);oy=hy-round(y*sc)
        # Use exact same ear contact point in every animation frame.
        im.alpha_composite(resize(p,round(128*sc)),(ox,oy))
        if ix==14:
            # A small chain badge keeps link selection distinct even in a still frame.
            badge(97,87,23)
            for u in (92,102):
                circ(u,87,7,ink,4)
        if ix==1:
            badge(98,86,23)
            d.text((98,86),'?',font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',34),anchor='mm',fill=ink)
        if ix==2:
            circ(94,90,23,white);circ(94,90,20,ink)
            for j in range(8):
                z=math.pi*j/4
                circ(94+12*math.cos(z),90+12*math.sin(z),3.7,(255,197,64) if (f-j)%8<3 else '#6f6562')
        if ix==7:
            circ(87,86,27,white);circ(87,86,23,'#eb5548');circ(87,86,15,white)
            line([(74,73),(100,99)],7,'#eb5548')
        if ix==15:
            d.polygon([(72,82),(112,82),(92,116)],ink)
            badge(92,80);circ(92,80,7,ink)
        if ix==16:
            badge(92,85,23);circ(92,79,7,ink)
            d.pieslice((80,88,104,108),180,360,ink)
    elif ix==4:
        hx=hy=64
        for col,w in [(white,9),(ink,5)]:
            for j in range(4):
                x=math.cos(j*math.pi/2);y=math.sin(j*math.pi/2)
                line([(64+q*x,64+q*y) for q in (14,55)],w,col)
        circ(64,64,6,white);circ(64,64,4,ink);head(96,33,23)
    elif ix==5:
        hx,hy=54,64
        for col,w in [(white,12),(ink,6)]:
            for p in [[(54,15),(54,113)],[(38,12),(54,17),(70,12)],[(38,116),(54,111),(70,116)]]:
                line(p,w,col)
        head(88,41,22)
    elif ix==6:
        hx,hy=8,117
        p=[(8,117),(21,86),(90,17),(110,37),(41,106)]
        d.polygon(p,ink);d.line(p+p[:1],white,6)
        line([(34,94),(93,35)],9,gold)
        if live:
            im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            hy=127-hy
            head(97,98,27)
        else:head(97,29,27)
    else:
        hx=hy=64
        if ix==13:hx,hy=64,7
        ang={8:90,9:0,10:45,11:135,12:0,13:90}[ix]
        for col,w in [(white,17),(ink,10)]:
            for deg in ([0,90] if ix==12 else [ang]):
                a=deg*math.pi/180
                def p(x,y):return (64+x*math.cos(a)-y*math.sin(a),64+x*math.sin(a)+y*math.cos(a))
                r=54 if deg%90==0 else 68
                line([p(-r,0),p(r,0)],w,col)
                for j in ([-1] if ix==13 else [1,-1]):
                    line([p(j*(r-15),-15),p(j*r,0),p(j*(r-15),15)],w,col)
        head(64,64,24 if ix!=13 else 29)
    return im,hx,hy
def cur(im,x,y,solid=False):
    sizes=[32,48,64,96]
    blobs=[];ix=6+len(sizes)*16;hdr=pack('<HHH',0,2,len(sizes))
    for n in sizes:
        b=resize(im,n).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if solid:
            # Crisp outside edge and antialiased colors inside the white keyline.
            opaque=Image.new('RGBA',b.size,'white')
            opaque.alpha_composite(b)
            outer=b.getchannel('A').point(lambda a:255 if a>=102 else 0)
            b=Image.new('RGBA',b.size);b.paste(opaque,mask=outer)
        rgba=b.tobytes('raw','BGRA')
        alpha=b.getchannel('A').point(lambda a:255 if a==0 else 0,mode='1').tobytes()
        assert len(alpha)==n*n//8
        data=pack('<IiiHHIIiiII',40,n,n*2,1,32,0,len(rgba),0,0,0,0)+rgba+alpha
        hdr+=pack('<BBBBHHII',n,n,0,0,round(x*n/128),round(y*n/128),len(data),ix)
        ix+=len(data);blobs.append(data)
    return hdr+b''.join(blobs)
def ani(frames,rate):
    def chunk(tag,data):return tag+pack('<I',len(data))+data+b'\0'*(len(data)%2)
    n=len(frames)
    h=pack('<9I',36,n,n,0,0,0,0,rate,1)
    return chunk(b'RIFF',b'ACON'+chunk(b'anih',h)+chunk(b'LIST',b'fram'+b''.join(chunk(b'icon',v) for v in frames)))
def check(files):
    user=ctypes.WinDLL('user32',use_last_error=True)
    gdi=ctypes.WinDLL('gdi32')
    class II(ctypes.Structure):
        _fields_=[('icon',W.BOOL),('x',W.DWORD),('y',W.DWORD),('mask',W.HANDLE),('color',W.HANDLE)]
    user.LoadImageW.restype=W.HANDLE
    user.LoadImageW.argtypes=[W.HANDLE,W.LPCWSTR,W.UINT,ctypes.c_int,ctypes.c_int,W.UINT]
    user.GetIconInfo.argtypes=[W.HANDLE,ctypes.POINTER(II)]
    user.DestroyCursor.argtypes=[W.HANDLE];gdi.DeleteObject.argtypes=[W.HANDLE]
    log=[]
    for p,x,y in files:
        for sz in (32,48,64,96):
            h=user.LoadImageW(None,str(p),2,sz,sz,16)
            if not h: raise ctypes.WinError(ctypes.get_last_error())
            info=II()
            assert user.GetIconInfo(h,ctypes.byref(info)),p
            log.append((p.name,sz,info.x,info.y))
            assert not info.icon and info.color and info.mask
            assert abs(info.x-round(x*sz/128))<=1 and abs(info.y-round(y*sz/128))<=1,log[-1]
            gdi.DeleteObject(info.mask);gdi.DeleteObject(info.color);user.DestroyCursor(h)
    print('Windows LoadImageW + GetIconInfo passed',len(log),'cursor sizes')
    (base/'_control'/('wand.txt' if len(files)==1 else 'ragdoll-cursors.txt' if files[0][0].parent.name=='Ragdoll' else 'cursors.txt')).write_text('\n'.join(map(str,log)),encoding='utf-8')
if __name__=='__main__':
    ico=pointer(0,0,1)[0]
    ico.save(work/'mimo.ico',sizes=[(s,s) for s in (16,24,32,48,64,128)],bitmap_format='bmp')
    grid=Image.new('RGB',(9*114,4*118),'#edebea')
    files=[]
    with zipfile.ZipFile(work/'themes.zip','w',zipfile.ZIP_DEFLATED) as zip:
        for g in range(2):
            folder='Ginger' if g else 'Ink'
            (work/folder).mkdir(exist_ok=True)
            for ix,role in enumerate(roles):
                frames,rate={0:(12,12),2:(8,5),3:(8,5),14:(6,9)}.get(ix,(1,0))
                blobs=[]
                for f in range(frames):
                    im,x,y=pointer(ix,g,f)
                    if not f:
                        pic=resize(im,85)
                        at=((ix%9)*114+14,(g*2+ix//9)*118)
                        grid.paste(pic,at,pic)
                        ImageDraw.Draw(grid).text((at[0]+40,at[1]+95),role,anchor='mm',fill='#161419',font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14))
                    blobs.append(cur(im,x,y))
                file=work/folder/(role+('.ani' if rate else '.cur'))
                file.write_bytes(ani(blobs,rate) if rate else blobs[0])
                zip.write(file,folder+'/'+file.name)
                files.append((file,x,y))
    grid.save(work/'roles.png')
    check(files)
