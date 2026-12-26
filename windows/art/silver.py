"""Silver shaded shorthair. Pose coordinates are in the shared 128 px Mimo rig."""
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFilter
import draw as r
from draw import oval,stroke,fill,blank,spin,S,tau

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
    # Rings run across the curve, so the end of a curled tail stays light.
    curve=r.path(*points)
    stroke('#c1c7d1',6,*points)
    for i in range(65):
        k=min(i//4,15)
        u=i/4-k
        x,y=[a+(b-a)*u for a,b in zip(curve[k],curve[k+1])]
        w=5.8+1.55*sin(i*pi/64)
        ring=max(0,cos((i-11)*tau/17))**2
        tip=max(0,(i-52)/12)
        v=round(222-8*i/64-27*ring-22*tip)
        oval(x,y,w,w,(v-9,v-5,v+2))
        oval(x-.7,y-.7,w*.84,w*.84,(v+3,v+6,v+11))

def almond(x,y,side,w,eye,glare):
    # The tilted upper eyelid is the edge of the eye itself. The pupil
    # hangs from it and shortens as the eye closes.
    h=eye*(7.1-1.85*glare)
    tilt=eye*(.92+1.3*glare)
    def point(u,v):
        return x+side*w*u,y+h*v-tilt*u
    inner=point(-1,.28)
    outer=point(1,-.16)
    lid=(*inner,*point(-.53,-.20),*point(.26,-.26),*outer)
    fill('#d3db8b',*lid,*point(.74,.74),*point(-.27,1.04),*inner)
    px,py=point(.04,-.10)
    oval(px,py+.27*h,1.65-.48*glare,.36*h,'#292630')
    oval(px-.45,py+.16*h,.4,.43,snow)
    stroke('#413d44',(.45,.56),*inner,*point(-.27,1.04),*point(.74,.74),*outer)
    stroke('#302f38',(.46,.74),*lid)
    fill('#302f38',*point(.73,-.28),*point(.96,-.24),*point(1.1,-.19),*point(1.27,-.12),
         *point(1.16,-.03),*point(1,.09),*point(.85,.11))

def bib(x,y,k=0):
    oval(x+2,y+12-4*k,17,17-5*k,'#edf0f4')
    oval(x,y+11-4*k,15,16-6*k,snow)

def head(x,y,angle=0,eye=1,face=0,mouth=0,glare=.5):
    layer=blank()
    r.d=ImageDraw.Draw(layer)
    cx=x+3*(1-face)
    for side in (-1,1):
        def ear(col,*p):
            fill(col,*[cx+side*v if j%2==0 else y+v for j,v in enumerate(p)])
        ear('#9397a6',10,-17,12,-24,21,-31,26,-31,27,-23,25,-14,22,-8)
        ear('#eeeef2',10,-17,15,-25,23,-29,25,-29,25,-24,24,-17,21,-11)
        ear('#d39fa5',13,-17,16,-22,20,-25,23,-26,23,-22,22,-16,20,-13)
        ear('#f5c9c8',16,-17,18,-20,20,-22,22,-23,22,-19,21,-16,19,-15)
    oval(cx,y-2,27,21.7,'#9296a4')
    oval(cx,y-2.5,26.6,21.1,'#d4d8df')
    oval(cx,y+.2,26.1,18.3,'#eceef0')
    oval(cx,y+4,24.8,14.1,'#f9f9f7')
    mx=cx-5*(1-face)
    for j in (-1,1):
        X=mx+j*(9.5+.55*face)
        Y=y+j*(1-face)*.8
        w=5.65-(1-face)*(1.22 if j<0 else .15)
        if eye>.21:
            almond(X,Y,j,w,eye,glare)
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
        stroke('#65555c',.61,mx,y+7,mx,y+8,mx,y+9,mx,y+10)
        for j in (-1,1):
            stroke('#65555c',(.70,.26),mx,y+10,mx+j,y+10.4,mx+1.6*j,y+10.8,mx+2.4*j,y+11.6)
    for k,col in ((2.6,'#815e61'),(1.94,'#eaa7a5')):
        fill(col,mx-k,y+5,mx-k,y+4,mx+k,y+4,mx+k,y+5,mx+k,y+5.8,mx,y+6+k*.7,mx,y+6+k*.7,mx,y+6+k*.7,mx-k,y+5.8,mx-k,y+5)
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

def groom(i,k,rise):
    # Two strokes across the inner edge of the hind paw, then a suspicious pause.
    # The heel stays anchored to the haunch as the toes roll towards the viewer.
    t=tau*i/12
    lick=(0,.48,1,.72,.08,.35,.95,.66,0,0,0,0)[i]
    dip=(0,.52,1,.58,.08,.45,.95,.55,.10,0,0,0)[i]
    lift=k*(1-.12*max(0,-sin(t))**2)
    hx=44+5*k+2*dip
    hy=63-9*k+4*dip
    angle=3+14*lift+5*dip
    tail(74,93,86,102+4*k-18*rise,101+3*k-6*rise,102-53*rise,112-2*k-27*rise,97-k*(10+5*sin(t))-80*rise)

    # Rounded silver flank, white belly and two weight-bearing front legs.
    oval(62+4*k,84,26+3*k,22,coat)
    oval(77+4*k,89,12+3*k,17,'#bcc3cf')
    oval(76+4*k,88,12+3*k,16,'#e0e4ea')
    oval(55,83,20,21,'#f5f6f7')
    for x in (40,56):
        foot=x-3*k
        stroke('#bdc3cc',(8.8,7.6),x+3,75,x,87,foot,94,foot,100)
        stroke(snow,(8,6.6),x+3,75,x,87,foot,94,foot,100)
        oval(foot,100,7.6,6.6,snow)
    bib(hx,hy)
    head(hx,hy,angle,1-.72*dip,.88+.12*k,glare=.53+.33*lift)

    # The leg swings out before folding up against the cheek.
    px=72-2*lift+12*sin(pi*lift)
    py=96-29*lift+dip
    for color,w in ((shade,10.5),('#e3e7ed',9.3)):
        stroke(color,(w+1,w),80,93,89,90,px+7*lift,py+11*lift,px,py)
    stroke('#f7f8f9',(7.5,9.3),81,94,87,91,px+7*lift,py+11*lift,px,py)
    oval(px,py,10.5,8.5+2*lift,'#a9afba')
    oval(px,py,9.45,7.65+2*lift,snow)
    # Roll the pads into view from the underside of the toes.
    roll=min(1,max(0,(lift-.23)*1.8))
    if roll:
        cy=py+(1-roll)*6
        oval(px,cy+2*roll,5.2,3.8*roll,pad)
        for dx,dy in ((-5,-2),(0,-5),(5,-2)):
            oval(px+dx,cy+dy*roll,2,2.25*roll,pad)

    # Rotate the mouth anchor with the head. The tongue curls up the paw
    # on the return stroke, instead of hanging below the chin.
    if lick>.1:
        a=angle*pi/180
        x=hx+10*sin(a)
        y=hy+10*cos(a)
        tx=x+(px-4-x)*lick
        ty=y+(py+(6 if i in (1,2,5,6) else 1)-y)*lick
        oval(x,y,3.4,2.25,'#662f40')
        for color,w in (('#b04f67',2.56),('#ff8d9f',1.98)):
            stroke(color,(w-.65,w),x,y+.4,x+2*lick,y+6*lick,tx-3*lick,ty+2*lick,tx,ty)

def special(row,i):
    phase=(row-24)//2
    t=tau*i/12 if not phase else 0
    u=1 if not phase else (i if phase==1 else 11-i)/11
    k=u*u*(3-2*u)
    if k==0:return r.pose(6 if phase==1 else 0,0,3)
    if row%2 and phase:
        # Rise from the sleeping pose, or plant both feet before standing.
        step=i if phase==1 else 11-i
        if step<4:
            return r.pose(5,8-2*step,3) if phase==1 else r.pose(7,11-2*step,3)
        u=(step-3)/8
        k=u*u*(3-2*u)
    elif u<.2:
        return r.pose(7,2+i*2,3) if phase==1 else r.pose(3,0,3)
    r.cat=blank()
    r.d=ImageDraw.Draw(r.cat)
    if row%2==0:
        bowl(t,k)
    else:
        rise=max(0,(i-5)/7) if phase==2 else 0
        groom(i if not phase else 0,k,rise)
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
