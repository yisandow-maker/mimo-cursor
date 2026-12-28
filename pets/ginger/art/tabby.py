"""Golden mackerel tabby. Shared markings for motion, text reach and idle scenes."""
from math import cos, sin, pi
from PIL import Image, ImageDraw, ImageFilter
import draw as r
from draw import blank, fill, oval, stroke, spin, tau, S

fur='#ed983f'
shade='#d57932'
bar='#ab5224'
cream='#ffe3ad'
milk='#fffaf0'
pink='#ed8890'
edge='#884525'
ink='#462b27'

def outline():
    mask=r.cat.getchannel('A')
    rim=Image.new('RGBA',mask.size,edge)
    rim.putalpha(mask.resize((256,256)).filter(ImageFilter.MaxFilter(5)).resize(mask.size))
    rim.alpha_composite(r.cat)
    r.cat=rim

def tail(*points):
    # Short dark rings follow the tangent, including when the tail curls up.
    curve=r.path(*points)
    stroke(shade,5.5,*points)
    for i in range(49):
        j=min(15,i//3)
        u=i/3-j
        x,y=[a+(b-a)*u for a,b in zip(curve[j],curve[j+1])]
        shade_step=max(0,cos((i-10)*tau/14))
        tip=max(0,(i-40)/8)
        color=(round(239-47*shade_step+13*tip),round(157-58*shade_step+45*tip),round(66-24*shade_step+55*tip))
        oval(x,y,5.2,5.2,color)

def bib(x,y,k=0):
    oval(x+1,y+14-3*k,12,13-4*k,cream)
    oval(x,y+14-3*k,10,11-4*k,milk)

def paw(x,y,w=7,show=0):
    oval(x,y,w,w*.84,milk)
    if show:
        oval(x,y+1.7,w*.49*show,w*.36*show,pink)
        for dx,dy in ((-.53,-.17),(0,-.43),(.53,-.17)):
            oval(x+w*dx,y+w*dy,w*.19*show,w*.21*show,pink)
    else:
        for j in (-1,1):
            stroke('#e5b986',(.52,.19),x+2*j,y+w*.72,x+2*j,y+w*.6,x+2*j,y+w*.45,x+2*j,y+w*.36)

def head(x,y,angle=0,eye=1,face=0,mouth=0,*,sleepy=False,look=0):
    layer=blank()
    r.d=ImageDraw.Draw(layer)
    cx=x+3*(1-face)
    # Broad cheeks, tall ears and a cinnamon M. Keep the eyes clear at 52px.
    for s in (-1,1):
        def ear(col,*args):
            fill(col,*[cx+s*v if i%2==0 else y+v for i,v in enumerate(args)])
        ear(shade,8,-16,12,-24,21,-34,25,-33,28,-30,26,-15,23,-6)
        ear('#ffbd68',10,-16,14,-24,21,-31,24,-31,26,-25,24,-15,21,-9)
        ear('#df8080',12,-17,15,-22,21,-28,23,-28,24,-24,22,-16,21,-12)
    oval(cx,y-.4,28.6,21.5,shade)
    oval(cx,y-1.2,28.2,20.9,'#f5a64c')
    oval(cx,y+5.2,26.7,14.4,'#ffbc69')
    mx=cx-5*(1-face)
    for s in (-1,1):
        stroke(bar,(1.9,.45),mx+s*7,-20+y,mx+6*s,y-17,mx+7*s,y-13,mx+4*s,y-9)
        stroke(bar,(1.75,.5),mx+s*1.2,y-20,mx+1*s,y-15,mx+3*s,y-14,mx+2*s,y-8)
        for n in range(2):
            a=cx+s*(26-2*n)
            b=y+5*n
            stroke('#b86027',(1.65,.25),a,b,a-3*s,b+2,mx+17*s,b+1,mx+13*s,b+3)
    oval(mx,y+12,12,6.6,milk)
    for s in (-1,1):
        X=mx+s*10
        Y=y+.65*s*(1-face)
        w=5.65-(1-face)*(1 if s<0 else .1)
        oval(mx+s*5,y+8.4,7.1,5.25,'#ffedc8')
        for j in range(2):
            stroke('#fff2cf',(.63,.18),mx+10*s,y+7+3*j,mx+15*s,y+6+3*j,mx+21*s,y+6+4*j,mx+25*s,y+5+6*j)
        if sleepy:
            # A heavy upper lid hides part of the iris. The lower lid barely moves.
            lid=Y+2.2-6*eye
            if eye>.12:
                oval(X,Y,w,4.4,ink)
                oval(X,Y,w-.7,3.7,'#eab056')
                oval(X-1,Y,2.45,3.8,ink)
                if eye>.34:oval(X-2,lid+1.7,.72,.72,milk)
                fill('#f5a64c',X-6,Y-5,X-6,Y-5,X+6,Y-5,X+6,Y-5,
                     X+6,Y-5,X+6,lid-.6,X+6,lid-.6,X+2,lid+.6,X-2,lid+.6,X-6,lid-.6)
            stroke(ink,(.85,1.05),X-w,lid-.6,X-2,lid+.6,X+2,lid+.6,X+w,lid-.6)
        elif eye>.22:
            h=5.85*eye
            oval(X,Y,w+.65,h+.65,ink)
            oval(X,Y+.21,w-.42,h-.45,'#f9ce65')
            oval(X-.42-1.25*look,Y-.35*look,2.75,h*.89,'#2e2020')
            oval(X-1.55-1.25*look,Y-h*.41,1,1,milk)
        else:
            b=3 if eye>=0 else -3.7
            stroke(ink,1.05,X-w,Y,X-w*.5,Y+b,X+w*.5,Y+b,X+w,Y)
    if mouth:
        oval(mx,y+11,6.6,6.1*mouth,'#702f36')
        oval(mx,y+13,4.1,3*mouth,'#f98791')
        for s in (-1,1):
            X=mx+s*4
            fill(milk,X-1.25,y+8,X-.8,y+7,X+.8,y+7,X+1.25,y+8,X+.7,y+12,X,y+12,X-1.25,y+8)
    else:
        stroke(ink,.6,mx,y+7,mx,y+8,mx,y+9,mx,y+10)
        for s in (-1,1):
            stroke('#80412d',(.63,.33),mx,y+10,mx+s*1.5,y+11.7,mx+s*3.5,y+11.8,mx+s*4.4,y+10)
    for w,c in ((3.2,'#933f32'),(2.45,'#f58884')):
        fill(c,mx-w,y+5,mx-w,y+3.6,mx+w,y+3.6,mx+w,y+5,mx+w,y+6,mx,y+8,mx,y+8,mx,y+8,mx-w,y+6,mx-w,y+5)
    r.cat.alpha_composite(spin(layer,angle,cx,y))
    r.d=ImageDraw.Draw(r.cat)

def mitten(x,y,pads=0,resting=False):
    # White toe tips follow the wrist instead of a disk at the end of a tube.
    if resting:
        oval(x+.4,y+2,8,6.8,'#e2a25c')
        oval(x,y+1,7.8,6.9,'#f2c88f')
    oval(x,y,7.3,6.6,milk)
    side=1-2*pads
    for j in (-1,0,1):
        tx=x+j*4
        ty=y+side*(3.4-.75*abs(j))
        oval(tx,ty,3.32,3.8,milk)
        if pads:
            oval(tx,ty,1.33*pads,1.65*pads,pink)
    if pads:oval(x,y+1.6,3.5*pads,2.8*pads,pink)
    else:
        for j in (-1,1):
            stroke('#e3b784',(.48,.1),x+2*j,y+6,x+2*j,y+5,x+2*j,y+4,x+2*j,y+3)

def text_pose(x,y,px,py,reach,down,blink,angle):
    # Lift from the chest, leaving room for a short diagonal foreleg below the chin.
    x+=3+4*reach
    y-=(6 if down else 18)*reach
    lift=reach if not down else 0
    oval(74,93,27,23,shade)
    oval(73,92,27,23,fur)
    oval(72,99,21,15,'#ffbf70')
    fill(fur,38,74-15*lift,65,54-14*lift,97,76-7*lift,98,99,
         89,112,66,118,47,110,36,103,33,92-16*lift,38,74-15*lift)
    r.stripes(79,77-4*lift)
    oval(82,99,15,13,'#ffb55f')
    u=sin(pi*reach)
    px-=4*(1-reach)+2*u
    py+=7*u if down else 0
    sx=46-3*reach
    sy=91-14*lift
    path=(sx,sy,sx-2-15*reach,sy+7-11*lift,px+9*reach-6*lift,py-7+23*lift,px,py)
    stroke('#d47d34',(11,6.7),*path)
    stroke(fur,(11.8,6.25),sx+1,sy-1,*path[2:])
    # Break up the contour at the shoulder, with stripes that turn with the arm.
    oval(sx+4,sy-1,12,11,fur)
    if reach>.22:
        for v in (6,9):
            ax,ay=r.path(*path)[v]
            stroke('#be632a',(1.35,.25),ax-4*lift,ay+4,ax-1*lift,ay+4,ax+2,ay+2,ax+4*lift,ay-2)
    mitten(px,py,max(0,min(1,(reach-.32)/.48)))
    # A small crease separates the weight-bearing foreleg from the chest.
    stroke(shade,(10,8),66,91-7*lift,65,94,67,102,63,109)
    stroke(fur,(11,6.9),66,89-7*lift,65,93,67,101,63,109)
    stroke('#c76b29',(1.25,.22),74,93,70,95,68,95,64,94)
    mitten(63,109)
    bib(x,y)
    head(x,y,angle,blink,.35,look=reach)
    outline()

def slouch(t,k):
    # The hips slide right while his head tips left. One leg slips out first.
    breath=k*cos(t)
    settle=sin(pi*k)
    doz=k*max(0,-cos(t))
    x=45+4*k+10*settle-2*doz
    y=63-11*k-10*settle+1.3*breath+4*doz
    belly=84+4*k+1.6*breath
    tail(74,93,88,102,105,100-4*k,111,96-k*(16+7*sin(t)))
    oval(62+4*k,84,29+9*k,22+6*k,shade)
    oval(62+4*k,83,28+9*k,23+5*k,fur)
    stroke(fur,(21,27),x+5,y+9,x+16,59,72,72,64+5*k,83)
    for j in (-1,1):
        u=k-j*.13*settle
        fx=62+j*(14+31*u)
        fy=99+(4+6*j)*u+max(j,0)*k*1.5*sin(t)
        hip=62+j*(13+9*u)
        stroke(shade,(14,9),hip,90,hip+9*j,93,fx-5*j,fy,fx,fy)
        stroke('#ffb75f',(12.8,8),hip,90,hip+9*j,93,fx-5*j,fy,fx,fy)
        paw(fx,fy,7+(3.5+j*.5)*u,u)
    oval(62+2*k,belly+3,19+10*k,15+5*k,'#ffcc81')
    oval(62+2*k,belly+4,14+9*k,11+2*k,milk)
    bib(x+5*k,y)
    # One arm drapes down the outside of the thigh. The other slips over the belly.
    for side in (-1,1):
        near=side>0
        a=x+9*side+(22 if near else -4)*k
        b=48+8*side+(19 if near else -4)*k+1.3*k*sin(t)
        h=100-(7 if near else 9)*k+(.85 if near else .35)*breath
        arm=(a,69,a+side*7*k,78,b+side*3*k,h-8,b,h)
        stroke('#db8534',(11.5,7.7),*arm)
        stroke(fur,(12,6.6),a,68,*arm[2:])
        oval(a,68,12.3,10,fur)
        for v in (5,9):
            ax,ay=r.path(*arm)[v]
            stroke('#bf6329',(1.5,.23),ax+side*7,ay-3,ax+side*4,ay,ax+side,ay,ax-side*3,ay-1)
        mitten(b,h,resting=True)
    head(x,y,3+12*k+4*doz,1-.54*k-.44*doz,.88-.2*k,sleepy=k>.45)

def pompom(t,k):
    # The ball descends on its cord, squashes against the crown and rebounds.
    bob=k*max(0,sin(t))**2
    x=44+2*k
    y=63+13*k+4*bob
    tail(75,94,93,103,101,98,110,97-k*(13+7*cos(t)))
    oval(64,85,27+10*k,22,shade)
    oval(63,84,27+10*k,22,fur)
    oval(73,86,13+10*k,18,'#ffb659')
    for i in range(3):
        a=67+7*i
        stroke(bar,(1.9,.35),a,72,a+3,74,a+4,78,a+2,81)
    for j in (-1,1):
        fx=48+9*j-6*k
        stroke(fur,(10,7),51+8*j,86,52+9*j,93,fx,100,fx,100)
        paw(fx,100)
    paw(79+5*k,99,6)
    bib(x,y,.64*k)
    head(x,y,3-6*bob,1-.96*bob,.88)
    if k>.08:
        size=min(1,(k-.08)*3)
        bx=x+6*k*cos(t)
        radius=11*size
        by=max(radius+5,y-22-radius-37*(1-k)-9*k*max(0,-sin(t))+bob)
        stroke('#b39878',.94,47,6,47,11,bx,by-10,bx,by)
        oval(bx,by,radius+1,radius+1-1.8*bob,'#af998b')
        oval(bx,by,radius,radius-1.8*bob,'#e4e3e7')
        oval(bx-1,by-1,radius*.90,radius*.82-1.6*bob,milk)
        for j in range(9):
            a=tau*j/9
            oval(bx+.8*radius*cos(a),by+.75*(radius-2*bob)*sin(a),radius*.18,radius*.18,milk)

def rest(row,i):
    phase=(row-24)//2
    step=i if phase==1 else 11-i
    if phase and step<4:
        if step==0:return r.pose(6 if phase==1 else 0,0,1)
        return r.pose(5,8-2*step,1) if phase==1 else r.pose(7,11-2*step,1)
    u=(step-3)/8 if phase else 1
    k=u*u*(3-2*u)
    r.cat=blank()
    r.d=ImageDraw.Draw(r.cat)
    (slouch if row%2==0 else pompom)(0 if phase else tau*i/12,k)
    outline()
    scene=blank()
    r.d=ImageDraw.Draw(scene)
    oval(65,109,39,5,(55,30,24,56))
    scene=scene.filter(ImageFilter.GaussianBlur(2.8*S))
    rim=Image.new('RGBA',scene.size,milk)
    rim.putalpha(r.cat.getchannel('A').resize((128,128)).filter(ImageFilter.MaxFilter(5)).resize(scene.size))
    scene.alpha_composite(rim)
    scene.alpha_composite(r.cat)
    return scene.resize((128,128),Image.Resampling.LANCZOS)
