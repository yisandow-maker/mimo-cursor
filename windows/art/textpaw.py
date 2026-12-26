"""Animate the text-mode reach on its own sheet, with an independent paw target and both screen-edge poses."""
import draw as rig
from draw import blank,oval,stroke,head,fill,stripes,work,out,S,pt
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFilter,ImageOps
def mix(k,keys):
    for (i,a),(j,b) in zip(keys,keys[1:]):
        if i<=k<=j:
            u=(k-i)/(j-i)
            return a+(b-a)*u*u*(3-2*u)
    return keys[-1][1]
def pose(ginger,down,ix):
    # Frames 0..23 breathe and blink. 24..71 single hook. 72..119 double tap.
    idle=ix<24;twice=ix>=72;k=0 if idle else (ix-24)%48
    theta=2*pi*(ix/24 if idle else k/47)
    bend=sin(theta)
    if twice:
        hits=[13,26]
        path=[(0,0),(4,.08),(9,.55),(13,1),(15,.98),(20,.6),(22,.6),(26,1),(28,.98),(33,.54),(42,0),(47,0)]
    else:
        hits=[20]
        path=[(0,0),(7,.035),(12,.43),(16,.59),(20,1),(23,1),(27,.84),(35,.48),(43,0),(47,0)]
    reach=mix(k,path)
    # The torso anticipates the gesture. The paw follows a different, faster curve.
    lean=mix(k,[(0,0),(5,-.16),(13,.98 if twice else .48),(20,.71 if twice else 1),(27,.97 if twice else .8),(36,.23),(42,-.05),(47,0)])
    gaze=mix(k,[(0,0),(7,1),(30,1),(43,.1),(47,0)])
    blink=mix(ix,[(0,1),(14,1),(15,.38),(16,0),(17,1),(23,1)]) if idle else mix(k,[(0,1),(31,1),(33,0),(35,1),(47,1)])
    from plume import tail,bib,outline,head as fluffy
    rag=ginger==2
    rig.orange=ginger==1
    rig.fur,rig.dim,rig.accent,rig.rim=('#f49a41','#d3752f','#df7c33','#fff3d1') if ginger else ('#0c0b10','#07070a','#232127','#f6d184')
    rig.stripe='#ba5a24'
    if rag:rig.fur,rig.dim,rig.accent='#d3bda8','#e8ddd4','#92776a'
    fur=rig.fur;dim=rig.dim
    rig.cat=blank();rig.d=ImageDraw.Draw(rig.cat)
    # Fully planted rump, wrist and far foot.
    y=76+1.25*bend-(10 if down else 0)+lean*(10 if down else -5)
    x=55-3*lean
    end=102-6*bend-11*reach
    if ginger==4:pass  # Schnauzer draws a short tail with the torso.
    elif ginger==3:
        from silver import tail,outline,text_pose
        tail(82,99,97,107,109,111,113-2*bend,end)
    elif rag:tail(82,99,97,107,109,111,113-2*bend,end)
    else:stroke(dim,(5.4,2.3),82,101,97,109,115,111,118-2*bend,end)
    if rig.orange:stroke(rig.stripe,2.5,114,end+4,115,end+3,116,end+2,116,end+2)
    angle=(-3-9*gaze+3*reach if not down else 7+7*lean)+bend*2
    px=49-32*reach-11*sin(pi*reach)
    py=107-(7 if down else 63)*reach-(22 if down else 9)*sin(pi*reach)
    swipe=0 if twice else mix(k,[(0,0),(21,0),(27,1),(35,0),(47,0)])
    py+=swipe*(4 if down else 10)
    if ginger==4:
        from schnauzer import text_pose
        text_pose(x,y,px,py,reach,down,lean,blink,angle,bend)
    elif ginger==3:
        text_pose(x,y,px,py,reach,down,lean,blink,angle)
        outline()
    elif rag:
        from plume import torso,reach_arm
        y-=3.6*lean
        x+=1.2*lean
        px-=5*(1-reach)+2*sin(pi*reach)
        py+=1.4+3*sin(pi*reach) if not down else 1.4-2.8*reach+6*sin(pi*reach)
        torso(x,y,lean)
        reach_arm(x,y,px,py,reach,down)
        fluffy(x,y,angle,blink,.55)
        outline()
    else:
        fill(fur,x-8,y,x+7,y-8,94,74,94,100,96,115,84,116,71,116,47,116,42,114,x-8,y)
        oval(76,99,19,16,fur)
        stroke(dim,(8,6.8),x+1,y+9,x-3,95,x-7,102,47-3*lean,108)
        stroke(fur,(8,7),x+10,y+7,x+10,99,62,102,62-3*lean,109)
        stripes(73,82)
        # Look up at the cursor. Tilt and follow the paw back down.
        head(x,y,angle,blink,.55)
        elbowX=49-21*reach-11*sin(pi*reach)
        elbowY=100-(1 if down else 22)*reach-6*sin(pi*reach)
        for col,w in [(rig.accent,8.6),(fur,7.25)]:
            stroke(col,(w,w-.4),x-1,y+17,x-3,y+20,elbowX+6,elbowY+5,elbowX,elbowY,
                   elbowX-6,elbowY-4,px+3,py+(1 if down else 10),px,py)
        oval(px,py,8.4,8.4,fur)
        if reach>.32:
            # Peach-colored pads appear as the wrist turns toward the viewer.
            u=min(1,(reach-.32)/.48)
            tone='#ffc1ab' if ginger else '#f8a796'
            oval(px+.6,py+2.6,3.9*u,3.2*u,tone)
            for dx,dy in [(-4,-1),(-1,-4),(2.6,-3.4)]:
                oval(px+dx,py+dy,1.52*u,1.65*u,tone)
    shadow=blank();rig.d=ImageDraw.Draw(shadow)
    oval(74,115,33,4,(15,12,19,46))
    im=shadow.filter(ImageFilter.GaussianBlur(2.6*S))
    halo=Image.new('RGBA',rig.cat.size,'#fffefa')
    halo.putalpha(rig.cat.getchannel('A').resize((128,128)).filter(ImageFilter.MaxFilter(3 if rag else 5)).resize(im.size))
    im.alpha_composite(halo);im.alpha_composite(rig.cat)
    rig.d=ImageDraw.Draw(im)
    for h in hits:
        if 0<=k-h<6:
            u=(k-h)/6
            for a in [-.83,-.15,.56]:
                r1=11+7*u;r2=r1+6*(1-u)
                A=17+r1*cos(a);B=(100 if down else 44)+r1*sin(a)
                C=17+r2*cos(a);D=(100 if down else 44)+r2*sin(a)
                stroke('#ffbe40',1.65-.7*u,A,B,A,B,C,D,C,D)
    return im.resize((128,128),Image.Resampling.LANCZOS)
def frame(sheet,ix):
    x=ix%12*128;y=ix//12*128
    return sheet.crop((x,y,x+128,y+128))
def preview(sheets):
    text=Image.open(work/'live5-0.png').convert('RGBA')
    samples=Image.new('RGB',(8*145,4*146),'#f3f2ef')
    for col,ix in enumerate([0,34,40,44,51,85,92,98]):
        for row in range(4):
            down=row//2;ginger=row%2
            p=frame(sheets[ginger],down*120+ix)
            x=col*145+10;y=row*146+8
            samples.paste(p,(x,y),p)
            t=text.resize((54,54),Image.Resampling.LANCZOS)
            samples.paste(t,(x-18,y+(100 if down else 44)-44),t)
    samples.save(work/'paw-poses.png')
    gif=[]
    # Same scale ratio as the 68px desktop setting, enlarged for chat.
    for i in range(144):
        t=i*40
        page=Image.new('RGB',(476,183),'#faf9f7')
        ImageDraw.Draw(page).rectangle((238,0,475,182),fill='#343339')
        for g in [0,1]:
            size=136;X=67+g*238;Y=43
            if 480<=t<1920:ix=24+(t-480)//30
            elif 3360<=t<4800:ix=72+(t-3360)//30
            else:ix=(t//100)%24
            pic=frame(sheets[g],ix).resize((size,size),Image.Resampling.LANCZOS)
            page.paste(pic,(X+10-18,Y+20-47),pic)
            tip=text.resize((64,64),Image.Resampling.LANCZOS)
            page.paste(tip,(X-32,Y-32),tip)
        gif.append(page)
    gif[0].save(out/'预览'/'Mimo-Paw.gif',save_all=True,append_images=gif[1:],duration=40,loop=0,disposal=1)
if __name__=='__main__':
    sheets=[]
    for g in range(2):
        atlas=Image.new('RGBA',(1536,2560))
        for i in range(240):
            im=pose(g,i>=120,i%120)
            atlas.paste(im,(i%12*128,i//12*128))
        atlas.save(work/('paw-orange.png' if g else 'paw-black.png'))
        sheets.append(atlas)
    preview(sheets)
