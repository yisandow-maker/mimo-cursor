"""Qiuqiu's cushion and inclined cardboard scratcher, drawn in the 128 px pose space."""
from math import sin,cos,pi
import draw as r
import plume as cat
from draw import oval,stroke,fill,pt,S
from loaf import ease,milk,foot

def heart(x,y,w,c):
    fill(c,x,y+w,x-w*1.8,y-w*.25,x-w*.5,y-w*1.35,x,y-w*.48,
         x+w*.5,y-w*1.35,x+w*1.8,y-w*.25,x,y+w)

def cushion(g,left,right):
    # Piping and the top panel sink locally beneath each paw.
    if g<.02:return
    def coords(*v):
        return [54+g*(a-54) if i%2==0 else 108+g*(a-108) for i,a in enumerate(v)]
    l=84+8*left
    h=84+8*right
    top=(11,94,6,78,14,79,25,83,31,84,32,l,39,l,
         46,l,47,82,54,82,60,82,62,h,69,h,77,h,82,81,87,83,
         100,77,103,85,98,95)
    fill('#ae5561',*coords(*top,101,104,105,120,89,114,67,120,38,119,20,114,7,121,6,111,11,94))
    fill('#ec8690',*coords(*top,99,102,103,115,89,111,68,117,42,117,21,111,8,117,10,108,11,94))
    fill('#ffbfba',*coords(*top,96,103,16,107,11,94))
    stroke('#fff0db',1.2*g,*coords(11,96,24,106,84,107,98,96))
    for x in range(21,92,8):
        y=110-.004*(x-54)**2
        stroke('#ffdbbf',.8*g,*coords(x,y,x+1,y,x+2,y,x+3,y))
    heart(54,109,5.6*g,'#fff4dc')
    for x,d in [(39,left),(69,right)]:
        X,Y=coords(x,92+6*d)
        oval(X,Y,(7+4*d)*g,(1.25+d)*g,'#e99192')

def knead(u,phase,awake):
    rock=sin(phase)*u
    push=rock**2
    rise=sin(pi*u)
    hx=46+8*u+3*rock
    hy=81-32*u-9*rise+4*push-14*awake*(1-u)
    # Keep the hips still while the chest rocks over the active foot.
    cat.tail(90,93,111,109,119,74,105+6*cos(phase)*u,56+7*rock)
    oval(75,81,31,23,'#af9381')
    oval(75,77-2*u,30,23,'#d5bda8')
    oval(84,88,19,16,'#ecdcca')
    oval(56,hy+16,26,21,milk)
    pressure=[ease(.3+j*rock*.78) for j in (-1,1)]
    cushion(ease(u*1.5),*pressure)
    for j,d in zip((-1,1),pressure):
        lift=max(0,-j*rock)
        X=54+j*(15+lift*2)-6*(1-u)
        Y=99-u*(13-7*d+10*lift)
        foot((hx+j*13,hy+11),(X+4*j,Y-10),(X,Y),True,width=7.3)
        # Spread the toes under load, curl them on the way back up.
        w=7.6+1.7*d
        oval(X,Y,w,7.7-1.4*d,milk)
        for a in (-1,1):
            x=X+a*w*.32
            stroke('#c9998d',(.8,.35),x,Y+6-d,x,Y+5,x,Y+4,x+.6*a,Y+3)
    cat.bib(hx,hy-2,.45)
    eye=(1-u if awake else rise*.72)
    cat.head(hx,hy,-6*rock+2,eye if u<.9 else -.1,.94)
    if u>.98:
        h=cos(phase)
        heart(91+2*rock,29+4*h,6.6+1.3*h,'#f37881')
        heart(101,18+2*rock,3.5-h,'#ffb3a6')

def board(g):
    if g<.02:return
    def xy(x,y):return pt(34+(x-34)*g,111+(y-111)*g)
    def poly(c,*p):r.d.polygon([xy(*q) for q in p],fill=c)
    def line(c,w,*p):r.d.line([xy(*q) for q in p],fill=c,width=max(1,round(w*S*g)))
    # Side of a triangular stand, corrugated face and two bound edges.
    poly('#936045',(6,109),(10,41),(25,32),(49,110))
    poly('#df9861',(9,108),(12,48),(26,108))
    poly('#965a3e',(12,44),(16,88),(21,100),(13,100))
    poly('#834b32',(9,36),(36,32),(62,108),(29,113))
    poly('#e6a765',(11,38),(35,34),(59,106),(30,110))
    poly('#ffe2a0',(14,40),(33,38),(55,103),(32,106))
    for i in range(15):
        y=43+4.2*i
        x=15+1.18*i
        line('#bb7945',1.7,(x,y),(x+18+.28*i,y-2))
        line('#fff2c9',1,(x,y+1.6),(x+18+.28*i,y-.4))
    line('#804831',2,(10,36),(29,111),(61,107))
    line('#558a85',5,(10,37),(36,33))
    line('#86c7b5',2,(10,35),(36,31))
    line('#467675',6,(28,111),(62,107))
    line('#83c6b4',2,(29,109),(61,105))

def scratch(u,phase,awake):
    stretch=ease((u-.15)/.85)
    sway=sin(phase)*u
    pull=(1-cos(phase*2))*.5*u
    hx=46+29*stretch-2.5*sway
    hy=83-39*u-13*awake*(1-u)-7*sin(pi*u)+2*pull
    cat.tail(89,95,113,105,115,69,109+3*sway,59-8*u+5*pull)
    oval(81,83,26,25,'#aa8975')
    oval(80,79,26,24,'#d4baa6')
    oval(88,90,17,17,'#ecdac8')
    foot((91,91),(90,101),(78,105),True,width=6)
    oval(hx+1,hy+18,23,24,milk)
    board(ease(u*1.6))
    for j in (-1,1):
        # In contact from extension to the bottom of the stroke.
        # Lift off the board on recovery and replant on the next ridge.
        t=phase+(pi if j>0 else 0)
        drag=(1-cos(t))*.5
        up=max(0,-sin(t))
        Y=99+(54+34*drag+3*j-99)*stretch
        X=48+12*j+(30+8*j+10*drag+9*up-(48+12*j))*stretch
        sx=hx+13*j-4
        sy=hy+15+stretch*(9+4*j)
        elbow=(X+(sx-X)*.49+5*up, Y+(sy-Y)*.64+(9+3*j)*stretch)
        foot((sx,sy),elbow,(X,Y),j>0,width=6.7)
        if stretch>.75 and up<.25:
            for a in (-1,1):
                stroke('#9c715f',(.85,.3),X+2.3*a,Y+4,X+2*a,Y+6,X+2*a-1,Y+7,X+2*a-2,Y+8)
        if stretch>.95 and sin(t)>.35:
            for dx in (-2,2):
                stroke('#fffbea',(.5,1.7),X+dx-5,Y-19,X+dx-4,Y-15,X+dx-3,Y-11,X+dx-2,Y-8)
    cat.bib(hx,hy,.55)
    cat.head(hx,hy,7+3*sway,1-.92*max(0,sway)**12,.05,gaze=-.84)
    if stretch>.95:
        for i in range(3):
            t=(phase/pi+i*.31)%1
            x=24-16*t
            y=77+9*i-14*sin(pi*t)+16*t
            w=2.8*sin(pi*t)
            if w>.4:stroke('#e6a44e',(w,.5),x,y,x+1,y-1,x+2,y-1,x+3,y-2)
