"""Silver shaded shorthair. Pose coordinates are in the shared 128 px Mimo rig."""
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFilter
import draw as r
from draw import oval,stroke,fill,blank,spin,pt,S,tau

snow='#fffefa'
coat='#d0d5db'
shade='#a3aaba'
ink='#373744'
pad='#55434c'

def outline():
    alpha=r.cat.getchannel('A')
    rim=Image.new('RGBA',alpha.size,'#484956')
    rim.putalpha(alpha.resize((256,256)).filter(ImageFilter.MaxFilter(7)).resize(alpha.size))
    rim.alpha_composite(r.cat)
    r.cat=rim

def tail(*points):
    # Rounded tip, smoke rings, narrow at the root.
    curve=r.path(*points)
    for i in range(65):
        k=min(i//4,15)
        u=i/4-k
        x,y=[a+(b-a)*u for a,b in zip(curve[k],curve[k+1])]
        w=5.8+1.55*sin(i*pi/64)
        v=round(196-30*i/64-46*max(0,cos(i*.341)))
        if i>59:v=96
        oval(x,y,w,w,(v,v+4,v+13))
        if i<56:oval(x-1,y-1,w*.71,w*.71,(v+21,v+24,v+31))

def bib(x,y,k=0):
    oval(x+2,y+12-4*k,17,17-5*k,'#edf0f4')
    oval(x,y+11-4*k,15,16-6*k,snow)

def head(x,y,angle=0,eye=1,face=0,mouth=0,glare=.5,back=False):
    layer=blank()
    r.d=ImageDraw.Draw(layer)
    cx=x+3*(1-face)
    for side in (-1,1):
        def ear(col,*p):
            fill(col,*[cx+side*v if j%2==0 else y+v for j,v in enumerate(p)])
        ear('#9397a6',10,-17,12,-24,21,-31,26,-31,27,-23,25,-14,22,-8)
        ear('#eeeef2',10,-17,15,-25,23,-29,25,-29,25,-24,24,-17,21,-11)
        if not back:
            ear('#d39fa5',13,-17,16,-22,20,-25,23,-26,23,-22,22,-16,20,-13)
            ear('#f5c9c8',16,-17,18,-20,20,-22,22,-23,22,-19,21,-16,19,-15)
    oval(cx,y-2,27,21.7,'#9296a4')
    oval(cx,y-2.5,26.6,21.1,'#d4d8df')
    oval(cx,y+.2,26.1,18.3,'#eceef0')
    oval(cx,y+4,24.8,14.1,'#f9f9f7')
    for j in (-1,0,1):
        X=cx+6*j
        stroke('#b2b8c3',(1.8,.14),X,y-21+abs(j),X,y-17,X-j,y-14,X-j*2,y-10-abs(j)*2)
    if not back:
        mx=cx-6*(1-face)
        for j in (-1,1):
            X=mx+j*(9.7+.6*face)
            Y=y+j*(1-face)*1.1
            w=6.6-(1-face)*(1.7 if j<0 else .2)
            # Round pupils go from a hard sideways look to a wide stare.
            if eye>.21:
                h=6.85*eye
                oval(X,Y,w+.9,h+.9,'#221e29')
                oval(X,Y,w-.45,h-.35,'#9fa95d')
                oval(X,Y+.85,w-1,h*.78,'#d6df81')
                oval(X-.68,Y-.36,w*(.75-glare*.26),h*.85,'#161622')
                oval(X-2.25,Y-h*.42,1.57,1.48,snow)
                oval(X+1.6,Y+h*.42,.68,.68,'#b6ceda')
                # Cut the inner corners of the lids into an intent, angled look.
                inner=X-j*(w+1.25)
                outer=X+j*(w+1.25)
                low=Y-h+glare*6.1
                top=Y-h-.75
                fill('#e6e9ec',inner,low,inner+j*4,low-1,X,top,outer,top,outer,top-4,inner,top-5,inner,top-4)
                stroke('#282530',(.92,.32),inner,low,inner+j*4,low-1,X,top,outer,top)
            else:
                bend=-4 if eye<0 else 3.5
                stroke(ink,1.2,X-w,Y,X-3,Y+bend,X+3,Y+bend,X+w,Y)
            oval(mx+4*j,y+9,6.4,5.2,snow)
            for h in (0,3.2):
                stroke('#a7aab5',(.51,.14),mx+j*11,y+7+h,mx+j*14,y+6+h,mx+j*16,y+6+1.2*h,mx+j*18,y+6+1.35*h)
        if mouth:
            oval(mx,y+11,3.8,5*mouth,'#612738')
            oval(mx,y+12.1,2.65,3*mouth,'#ff919e')
        else:
            for j in (-1,1):
                stroke('#635666',(.8,.3),mx,y+9,mx+j,y+11.5,mx+3*j,y+11.7,mx+4.5*j,y+11)
        for k,col in ((3.7,'#5e4147'),(2.65,'#f2a6a7')):
            fill(col,mx-k,y+5,mx-k,y+3.7,mx+k,y+3.7,mx+k,y+5,mx+k,y+6,mx,y+6+k*.9,mx,y+6+k*.9,mx,y+6+k*.9,mx-k,y+6,mx-k,y+5)
    r.cat.alpha_composite(spin(layer,angle,cx,y))
    r.d=ImageDraw.Draw(r.cat)

def text_pose(x,y,px,py,reach,down,lean,blink,angle):
    oval(71,94,25,21.5,coat)
    oval(80,99,16,15,'#b4bbc8')
    stroke(shade,(9,8),x+10,y+12,70,93,67,105,65,108)
    stroke(snow,(8.5,7),x+9,y+12,68,93,66,105,64,108)
    ax=x-5
    elbow=ax-15*reach-9*sin(pi*reach)
    ey=99-(0 if down else 23)*reach
    for w,col in ((9,shade),(8,snow)):
        stroke(col,(w,w-1),ax,y+13,ax-3,y+22,elbow+5,ey+4,elbow,ey,elbow-5,ey-4,px,py+8*reach,px,py)
    oval(px,py,8.1,8.1,snow)
    if reach>.32:pads(px,py,min(1,(reach-.32)*2))
    bib(x+4,y,.17)
    head(x,y,angle,blink,.55,glare=.74-.62*reach)

def pads(x,y,u):
    oval(x,y+2,4*u,3*u,pad)
    for dx,dy in [(-4,-1.8),(0,-4.4),(4,-1.8)]:
        oval(x+dx*u,y+dy*u,1.6*u,1.8*u,pad)

def bowl(t,k):
    # A clear half-dome and a suspended toy. The paw makes contact at peak reach.
    swing=max(0,sin(t))**3*k
    flick=max(0,sin(t-.56))**2*k
    y=81-6*k
    fill('#cde6ed',23,y,30,y+51,99,y+51,107,y)
    oval(65,y,48,8,'#9f7b60')
    oval(65,y-2,48,8,'#f2c794')
    oval(65,y-2,42,6,'#746171')
    oval(67,y+6,36,22,coat)
    oval(64,y+9,33,17,'#eeeef1')
    tail(88,y+7,76,y+23,60,y+19,43,y+11)
    oval(67,y-4,25,19,coat)
    oval(67,y-6,20,19,snow)
    hx=67-8*(1-k);hy=y-16-6*sin(pi*k)-k+sin(t)*1.3
    head(hx,hy,-6*k+4*swing,1,.92,glare=.85-.65*swing)
    # Far paw hooks over the rim, near paw bats at the bobble.
    oval(86,y+3,9,6,shade)
    oval(85,y+2,8.7,6,snow)
    px=36+k-10*swing
    py=y+6-23*k-18*swing
    for w,col in ((8.5,shade),(7.4,snow)):
        stroke(col,(w,w-.4),52,y+2,39,y+6,px,py+12,px,py)
    oval(px,py,8.8,9,snow)
    if k>.4:pads(px,py,min(1,2*k-0.8))
    stroke('#8fabb7',1.5,23,y+1,30,y+51,99,y+51,107,y+1)
    stroke('#a8d1da',1.4,24,y,39,y+8,91,y+8,106,y)
    stroke('#ffffff',1,29,y+2,44,y+8,77,y+7,97,y+2)
    stroke('#ffffff',1.7,33,y+11,35,y+17,38,y+19,42,y+22)
    stroke('#e1fcff',1,96,y+16,94,y+20,91,y+22,88,y+24)
    if k>.1:
        bx=24-7*flick+1.5*cos(t);by=31-4*flick+16*(1-k)
        stroke('#877461',1.1,22,7,22,11,bx,by-9,bx,by)
        oval(bx,by,8.7,8.7,'#c6cad3')
        oval(bx-.8,by-1,7.9,7.6,snow)
        oval(bx-3,by-3,3,3,'#f2f8ff')

def stare(t,k):
    # Start turned away. The eyes open first, then narrow over the shoulder.
    turn=max(0,min(1,(k-.25)*1.55))
    x=54+23*turn
    y=64-8*k+sin(t)*1.2
    oval(60,79,31,28,shade)
    oval(60,78,30,27,coat)
    head(x,y,10*turn+2*sin(t),1,.97,glare=.16+turn*(.64+.17*cos(t)),back=k<.47)
    fill('#a7aeba',29,79,35,55,63,56,72,70,83,83,95,94,78,104,56,116,23,105,29,79)
    oval(54,85,27,22,'#d0d5dd')
    oval(51,84,24,21,'#e3e7ec')
    for j in range(3):
        stroke('#bac1cc',(2.4,.2),37+8*j,69-2*j,43+8*j,72-2*j,43+8*j,75-2*j,44+8*j,80-2*j)
    tail(35,96,44,110,84,117,100+5*sin(t),94-8*cos(t))
    if k==1 and 1< t <2.8:
        u=sin((t-1)*pi/1.8)
        for dx,dy in [(5,0),(0,8)]:
            stroke('#f5b72c',1.25,104-dx*u,30-dy*u,104,30,104,30,104+dx*u,30+dy*u)

def special(row,i):
    phase=(row-24)//2
    t=tau*i/12 if not phase else 0
    u=1 if not phase else (i if phase==1 else 11-i)/11
    k=u*u*(3-2*u)
    if k==0:return r.pose(6 if phase==1 else 0,0,3)
    if u<.2:
        return r.pose(7,2+i*2,3) if phase==1 else r.pose(3,0,3)
    r.cat=blank()
    r.d=ImageDraw.Draw(r.cat)
    (bowl if row%2==0 else stare)(t,k)
    outline()
    scene=blank()
    r.d=ImageDraw.Draw(scene)
    oval(66,111,39,4,(27,26,39,55))
    scene=scene.filter(ImageFilter.GaussianBlur(2.8*S))
    rim=Image.new('RGBA',scene.size,'white')
    rim.putalpha(r.cat.getchannel('A').resize((128,128)).filter(ImageFilter.MaxFilter(5)).resize(scene.size))
    scene.alpha_composite(rim)
    scene.alpha_composite(r.cat)
    return scene.resize((128,128),Image.Resampling.LANCZOS)
