"""Animate the text-mode reach on its own sheet, with an independent paw target and both screen-edge poses."""
import draw as rig
from draw import blank,oval,stroke,work,out,S,pt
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
    if ginger==2:
        from plume import tail,bib,outline,head as fluffy
    rag=ginger==2
    rig.orange=ginger==1
    rig.fur,rig.dim,rig.accent=('#f49a41','#d3752f','#df7c33')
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
    elif rig.orange:
        from tabby import tail,text_pose
        tail(82,99,97,107,109,111,113-2*bend,end)
    elif rag:tail(82,99,97,107,109,111,113-2*bend,end)
    else:raise ValueError(ginger)

    angle=(-3-9*gaze+3*reach if not down else 7+7*lean)+bend*2
    px=49-32*reach-11*sin(pi*reach)
    py=107-(7 if down else 63)*reach-(22 if down else 9)*sin(pi*reach)
    swipe=0 if twice else mix(k,[(0,0),(21,0),(27,1),(35,0),(47,0)])
    py+=swipe*(4 if down else 10)
    if ginger==4:
        from schnauzer import text_pose
        text_pose(x,y,px,py,reach,down,lean,blink,angle,bend)
    elif rig.orange:
        text_pose(x,y,px,py,reach,down,blink,angle)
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
    shadow=blank();rig.d=ImageDraw.Draw(shadow)
    oval(74,115,33,4,(15,12,19,46))
    im=shadow.filter(ImageFilter.GaussianBlur(2.6*S))
    halo=Image.new('RGBA',rig.cat.size,'#fffefa')
    halo.putalpha(rig.cat.getchannel('A').resize((128,128)).filter(ImageFilter.MaxFilter(3 if rag or rig.orange else 5)).resize(im.size))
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
