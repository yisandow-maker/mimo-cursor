"""Ragdoll rest poses, including independent limbs for rolling over and climbing out."""
from math import sin,cos,pi
from PIL import Image, ImageDraw, ImageFilter
import draw as r, plume as cat
from draw import blank,oval,stroke,fill,pt,S,work,out
from textpaw import frame
milk=cat.cream
def ease(t):
    t=max(0,min(t,1))
    return t*t*(3-2*t)
def start():
    r.cat=blank();r.d=ImageDraw.Draw(r.cat)
def finish():
    cat.outline()
    back=blank();r.d=ImageDraw.Draw(back)
    oval(68,105,41,6,(34,29,21,52))
    back=back.filter(ImageFilter.GaussianBlur(3*S))
    a=r.cat.getchannel('A').resize((128,128))
    rim=Image.new('RGBA',r.cat.size,'#fffefa')
    rim.putalpha(a.filter(ImageFilter.MaxFilter(3)).resize(back.size))
    back.alpha_composite(rim);back.alpha_composite(r.cat)
    return back.resize((128,128),Image.Resampling.LANCZOS)
def paw(x,y,X,Y,h,beans,dx=0):
    stroke('#c8b1a0',(h+1,h+.85),x,y,x+dx,y,X+dx,Y,X,Y)
    stroke(milk,(h+.85,h-.35),x,y-1,x+dx,y-1,X+dx,Y-1,X,Y-1)
    oval(X,Y,h+.3,h+.5,milk)
    if beans>0:
        oval(X,Y+1.6,3.8*beans,3.05*beans,'#e78891')
        for j in [-1,0,1]:
            oval(X+3.9*j,Y-4+1.6*abs(j),1.56*beans,1.65*beans,'#ed9d9f')
def resting_head(x,y,angle,scale,eye):
    # Pivot the head where it meets the ruff. The ear and cheek settle against the floor.
    body=r.cat
    start()
    cat.head(64,64,angle,eye,.95)
    n=round(scale*128*S)
    layer=r.cat.resize((n,n),Image.Resampling.LANCZOS)
    r.cat=body
    at=(round(x*S-n/2),round(y*S-n/2))
    shadow=blank()
    shadow.alpha_composite(layer,(at[0]+2*S,at[1]+S))
    shade=Image.new('RGBA',body.size,'#9e7767')
    shade.putalpha(r.ImageChops.multiply(shadow.getchannel('A'),body.getchannel('A')).point(lambda a:a*.36))
    body.alpha_composite(shade)
    body.alpha_composite(layer,at)
    r.d=ImageDraw.Draw(body)

def foot(base,knee,tip,near,showpad=0,width=6):
    # Two curved segments with a common tangent at the wrist / hock.
    x,y=base;u,v=knee;X,Y=tip
    dx=(X-x)*.13;dy=(Y-y)*.13
    curve=(x,y,x+(u-x)*.56,y+(v-y)*.42,u-dx,v-dy,u,v,u+dx,v+dy,X-.24*(X-u),Y-.35*(Y-v),X,Y)
    stroke('#b99e8d',(width+2.6,width+.9),*curve)
    stroke(milk if near else '#eee2d5',(width+2,width-.2),*curve)
    oval(X,Y,width+.4,width,milk if near else '#f7eee5')
    if showpad>.15:
        oval(X+.9,Y+.7,2.7*showpad,2.2*showpad,'#efa0a2')
        for j in (-1,0,1):
            oval(X+1+j*2.55,Y-3+abs(j),1.05*showpad,1.13*showpad,'#e88d98')

def belly(i,mode):
    # Profile from floor height. Feet turn in pairs, pelvis leads on the way back.
    u=i/11
    awake=mode==2
    turn=1 if mode==0 else ease(u) if mode==1 else 1-ease(u)
    hip=1 if mode==0 else ease((u-.09)/.82) if mode==1 else 1-ease(u/.72)
    tuck=1 if mode==0 else ease(u/.69) if mode==1 else 1-ease((u-.14)/.65)
    rise=ease((u-.32)/.68) if awake else 0
    angle=i*pi/6 if not mode else 0
    breath=sin(angle)
    start()
    # The spine stays on the ground. The long plume rests along the outside of the hip.
    back=103-10*rise
    arc=sin(pi*hip)
    if hip<.48:cat.tail(79+12*hip,90-12*rise,95+19*hip,99-27*rise,
             104+8*hip,101-48*rise,110-16*rise+4*hip,96-63*rise+hip*(3+2*breath))
    h=88-8*turn-10*rise
    farY=96-36*hip-5*arc
    foot((78,h),(83+6*hip,h-13*hip),(81+24*hip,farY),False,0,6)
    # The far forepaw is mostly hidden behind the ruff.
    foot((49,h),(48+3*tuck,h-16*tuck),(43+18*tuck,99-46*tuck+breath),False,0,5.5)
    fill('#ccb29f',39,h,43,h-21,85+3*turn,h-23,95,h-5,
         103,back-6,89,back+1,76,back+1,42,back+4,27,back-2,39,h)
    high=68-10*turn-2*breath-4*rise
    fill('#f4e9dd',35,h,48,high-7,88,high-5,95,h-4,
         96,back-7,83,back-3,70,back-2,51,back,33,back+1,35,h)
    fill(milk,36,h,36,high-4,59,high-3,73,high,
         82,high+1,92,high+7,90,h+1,
         86,back-12,81,back-9,76,back-9,
         78,back-8,78,back-8,79,back-7,
         73,back-6,68,back-6,62,back-7,
         63,back-6,63,back-6,64,back-5,
         46,back-4,34,back-8,36,h)
    if hip>=.48:
        wind=ease((hip-.48)/.52)
        cat.tail(91,85,111+8*wind,96,112-20*wind,99+10*wind,112-46*wind,95+6*wind+breath*1.4)
    # One relaxed rear leg projects beyond the other. The knee is tucked into the flank.
    foot((86,h+4),(86+9*hip,h+9-14*hip),(81+30*hip,99-18*hip-6*arc+breath),True,hip,6.8)
    oval(84,h+4,10,10,'#f6eade')
    oval(79,h,10,11,milk)
    x=46-5*turn-4*rise
    y=88-9*turn-28*rise-4*sin(pi*turn)
    tilt=12+48*turn-8*rise
    eye=1 if awake and i>3 else 0 if mode or i in (0,1,2,3,4,5,11) else (1 if i in (7,8,9) else .53)
    resting_head(x,y,tilt,1-.18*turn,eye)
    # Shoulder stays low while the wrist folds loosely back towards the chin.
    sx=55+2*tuck;sy=h+6
    X=57+6*tuck+4*sin(pi*tuck);Y=102-32*tuck-1.2*breath
    line=(sx,sy,55+12*tuck,sy+4,57+16*tuck,Y+7*tuck,X,Y)
    stroke('#ceb49f',(7.3,6.5),*line)
    stroke(milk,(6.7,5.8),*line)
    oval(X,Y,6.1,5.95,milk)
    oval(sx-.4,sy,6.7,7.35,milk)
    if tuck>.35:
        for dx in [-2,1]:
            stroke('#dcc2ae',(.62,.1),X+dx-1,Y-4.7,X+dx,Y-4.3,X+dx,Y-3.8,X+dx+.3,Y-3)
    return finish()
def box(i,mode):
    if mode==0:return cat.carton(i)
    start()
    entering=mode==1
    u=i/11
    s=ease(u) if entering else 1-ease(u)
    progress=sin(pi*u)
    grow=ease(u*1.8) if entering else ease((1-u)*1.8)
    def poly(col,*points):
        if grow>.015:r.d.polygon([pt(64+(x-64)*grow,98+(y-98)*grow) for x,y in points],fill=col)
    poly('#8c5e41',(24,26),(104,26),(104,105),(24,105))
    poly('#e3b274',(24,26),(32,12),(96,12),(104,26))
    poly('#deab6f',(24,26),(24,105),(9,95),(9,35))
    poly('#deab6f',(104,26),(104,105),(119,95),(119,35))
    poly('#654332',(28,29),(100,29),(100,102),(28,102))
    poly('#edbd83',(24,103),(104,103),(96,116),(32,116))
    poly('#fbda9f',(57,104),(71,104),(71,116),(57,116))
    # Hindquarters settle, then the shoulders turn and the paws follow.
    if s<.75:
        stand=ease((i-6)/5) if not entering else 0
        cat.tail(74,90-12*stand,88,102-14*s-32*stand,104-25*s,102-27*s-49*stand,112-55*s-18*stand,97-48*s-64*stand)
    oval(64,88-17*s,25+9*s,17+13*s,'#d2bba6')
    oval(56+8*s,85-21*s,22+10*s,18+11*s,milk)
    x=44+20*s+9*progress
    y=(87 if entering else 61)*(1-s)+54*s-(13 if entering else 7)*progress
    for j in (-1,1):
        X=48+16*s+j*(9+17*s+9*progress)
        Y=100-62*s+(10 if entering else 27)*progress+j*7*progress
        paw(52+12*s+j*(8+18*s),89-50*s,X,Y,7.3,s)
    cat.head(x,y,4+176*s,0 if entering and i<3 else 1,.95)
    if s>.7:
        for j in (-1,1):
            X=48+16*s+j*(9+17*s+9*progress)
            Y=100-62*s+(10 if entering else 27)*progress+j*7*progress
            paw(X,Y,X,Y,7.3,s)
    return finish()
def sprite(row,i):
    if row==24:return cat.carton(i)
    if row in (26,27) and i==0:return r.pose(6,0,2)
    if row in (28,29) and i==11:return r.pose(0,0,2)
    if row==26 and i==11 or row==28 and i==0:return cat.carton(0)
    return (belly if row%2 else box)(i,(row-24)//2)
def build():
    page=Image.new('RGB',(12*96,6*96),'#f0eeeb')
    seq=Image.new('RGBA',(1536,6*128))
    for row in range(24,30):
        for i in range(12):
            im=sprite(row,i)
            x,y,X,Y=im.getchannel('A').point(lambda v:255 if v>120 else 0).getbbox()
            assert min(x,y,128-X,128-Y)>0,(row,i,x,y,X,Y)
            seq.paste(im,(128*i,128*(row-24)))
            pic=im.resize((96,96),Image.Resampling.LANCZOS)
            page.paste(pic,(96*i,96*(row-24)),pic)
    page.save(work/'nap-review.png')
    sheet=Image.new('RGBA',(1536,30*128))
    sheet.paste(Image.open(work/'ragdoll-smooth.png').crop((0,0,1536,24*128)))
    sheet.paste(seq,(0,24*128))
    sheet.save(work/'ragdoll-rest.png')
    frames=[]
    for j in range(145):
        im=Image.new('RGB',(446,211),'#f0e7db')
        ImageDraw.Draw(im).rectangle((223,0,445,210),'#dce5dc')
        for n in (0,1):
            if j<12:r0,k=6,j
            elif j<36:r0,k=26+n,(j-12)//2
            elif j<96:r0,k=24+n,(j-36)//5
            elif j<108:r0,k=28+n,j-96
            elif j<125:r0,k=0,(j-108)//2
            else:r0,k=5,min(11,(j-125)//2)
            pic=frame(sheet,r0*12+k).resize((185,185),Image.Resampling.LANCZOS)
            im.paste(pic,(18+n*223,12),pic)
        frames.append(im)
    # Hold the relaxed pose at the same cadence as the desktop app.
    samples=[];times=[]
    for row,indices,duration in [(25,range(24),160),(29,range(12),30),(0,range(6),180),(5,range(12),80),(6,range(4),170),(27,range(12),50)]:
        for index in indices:
            pic=frame(sheet,12*row+index%12).resize((222,222),Image.Resampling.LANCZOS)
            single=Image.new('RGB',(280,214),'#e6ebe3')
            single.paste(pic,(29,-22),pic)
            samples.append(single);times.append(duration)
    samples[0].save(out/'预览'/'Mimo-Belly.gif',save_all=True,append_images=samples[1:],duration=times,loop=0,disposal=1)
    frames[0].save(out/'预览'/'Mimo-Rest-v4.gif',save_all=True,append_images=frames[1:],duration=30,loop=0,disposal=1)
if __name__=='__main__':build()
