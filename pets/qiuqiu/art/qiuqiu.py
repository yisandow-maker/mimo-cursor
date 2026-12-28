"""Qiuqiu idle scenes and manual prank. 12 frames per strip, three strips per scene."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'windows/art'))
from math import sin,cos,pi
from PIL import Image
import draw as r
import plume as cat
from draw import oval,stroke,fill,S,pt,work,base
from loaf import start,finish,resting_head,foot,ease,milk
from atlas import sheet
from qiuqiu_paws import knead,scratch

def book(x,y,w,h,cover,accent):
    # Cover, page block, cloth spine and a split ribbon at the fore edge.
    def rect(l,t,b,d,radius,c):
        r.d.rounded_rectangle((*pt(l,t),*pt(b,d)),radius*S,c)
    rect(x,y,x+w,y+h,3,cover)
    if h<6:return
    rect(x+4,y+1.9,x+w-.7,y+h-2,2,'#f4d9ad')
    rect(x+6,y+2,x+w-1,y+h-4,1,'#fff3da')
    stroke('#d4b489',.44,x+9,y+h-4,x+13,y+h-4,x+w-6,y+h-4,x+w-2,y+h-4)
    rect(x+.9,y+1,x+5,y+h-1,1.6,accent)
    rect(x+1,y,x+w,y+2.3,1,cover)

def pillow(u,phase,awake):
    s=sin(phase)
    lift=sin(pi*u)
    y=81-6*u-2*s
    oval(79,y+4,34,21,'#bca290')
    oval(76,y,34,22,'#d8c2ae')
    fill('#eee0cf',48,y+7,62,y-23,92,y-17,103,y+3,117,y+26,61,109,48,y+7)
    oval(88,87,19,15,milk)
    foot((89,85),(103,94),(111,99),True,width=6)
    cat.tail(101,82,116,94,91+10*lift,106,72+12*lift,98+2*s)
    oval(52,81,22,19,milk)
    stack=ease(u*1.8)
    if stack:
        yy=105-23*stack
        book(10,yy+11*stack,55,12*stack,'#b9773b','#edb368')
        book(16,yy,53,12*stack,'#376474','#70b2ac')
        if stack>.5:
            r.d.polygon([pt(x,yy+d) for x,d in [(52,2),(59,2),(59,15),(55,12),(52,15)]],fill='#d96350')
    foot((45,78),(29,84-6*u),(18+9*(1-u),95-9*u),True,width=6.5)
    # Rest the chin on the top cover. No vertical drift during breathing.
    eye=ease((1-u)*2) if awake else .6*lift
    resting_head(43-3*u,86-18*stack-12*lift-15*(1-u)*awake,4+12*u+.55*s,.95,eye)
    if u>.94:
        for j in range(2):
            r.typeat(75+j*10,44-11*j-2*s,'z' if not j else 'Z',12+j*2,'#524249',border=1)

def basin(u,phase,awake):
    s=sin(phase)
    jump=sin(pi*u)
    g=ease(u*1.7)
    y=104-31*g
    w=49*g
    if g>.06:
        oval(69,y,w,20*g,'#8897ac')
        oval(69,y,w-1,18*g,'#fffcf6')
        oval(69,y,w*.93,15*g,'#abb9ce')
    # The belly and folded haunch disappear behind the near wall.
    by=86-22*u-12*jump-1.3*s
    tuck=ease((u-.38)/.58)
    cat.tail(80,by,99,by+11,106-17*tuck,by,111-30*tuck,by-6-29*jump*(1-tuck))
    oval(76,by,31+6*u,19+9*u,'#b79b87')
    oval(73,by-3,33+5*u,20+6*u,'#d7c1ac')
    fill('#eadbcb',58,by-14,68,by-22,87,by-22,93,by-16,
         88,by-17,84,by-16,81,by-14,84,by-13,85,by-13,86,by-13,
         75,by-9,68,by-10,58,by-14)
    oval(89,by+13,19,16,'#b89b8a')
    oval(90,by+16,19,15,'#eddccd')
    oval(50,by+7,24,17,milk)
    if g:
        def shape(color,*p):
            fill(color,*[69+g*v if i%2==0 else y+g*v for i,v in enumerate(p)])
        shape('#8194ac',-49,0,-46,13,-48,28,-33,33,-12,41,22,41,35,32,
              45,25,46,12,49,0,36,20,-35,21,-49,0)
        shape('#cedced',-47,2,-44,13,-45,26,-31,31,-13,38,19,39,33,30,
              43,24,44,12,47,1,26,22,-30,20,-47,2)
        shape('#f0f5fa',-43,7,-40,25,-38,33,2,35,23,35,37,31,40,10,19,21,-29,20,-43,7)
        arc=(69-w,y,69-w*.93,y+24*g,69+w*.93,y+24*g,69+w,y)
        stroke('#98aac0',3*g,*arc)
        stroke('#fffdf9',1.9*g,*arc)
        if g>.7:
            oval(75,y+29,3.2,2.5,'#89a4bd')
            for j in (-1,0,1):oval(75+3.7*j,y+24+abs(j),1.25,1.5,'#89a4bd')
    # White ruff pours over the rim while the back stays tucked in.
    hy=84-18*u-25*jump-13*awake*(1-u)+.85*s
    cat.bib(43,hy-5,.83)
    eye=.93-.86*max(0,cos(phase-pi))**12
    resting_head(44-6*u,hy,6+9*u+2*s,.96,eye if u>.15 or awake else 0)

def nape(x,y,s):
    # Back of the head, a pair of seal points and a fluffy white collar.
    for j in (-1,1):
        def tuft(color,*points):
            fill(color,*[x+j*v if i%2==0 else y+v for i,v in enumerate(points)])
        e=s*3 if j<0 else 0
        tuft(cat.seal,7,-10,12,-16,20,-22,24+e,-23,24,-17,23,-7,19,0)
        tuft('#93756a',10,-9,13,-14,19,-18,22+e,-19,21,-11,21,-6,18,-4)
    oval(x,y+4,23,19,'#d9c7b7')
    for j in (-1,1):
        tuft('#f7eee3',0,-11,9,-12,19,-9,24,4,22,4,21,4,20,4,
             23,7,27,9,29,10,25,11,25,12,23,12,28,17,30,17,31,18,
             20,23,9,20,0,22)
        tuft('#baa08e',4,-13,8,-14,13,-13,16,-10,13,-10,11,-6,11,-3,9,-7,9,-10,4,-13)
        tuft(milk,1,-9,4,-4,6,3,9,5,7,4,7,3,7,2,18,10,19,13,24,14,15,19,6,18,0,19)
    oval(x,y+2,5,11,milk)

def hand(x,y,gap,size,front):
    # The index hooks behind the tuft, the bent thumb closes over it.
    ink,skin,shade='#7e5141','#ffdcc0','#efa986'
    def curve(c,w,*p):
        stroke(c,tuple(n*size for n in w),*[v*size+(x if i%2==0 else y) for i,v in enumerate(p)])
    def line(w,*p):
        curve(ink,(w+1.35,w+1.35),*p)
        curve(skin,(w,w),*p)
    if not front:
        line(8,17,-31,14,-27,12,-24,8,-19)
        line(10,10,-20,6,-17,4,-16,2,-13)
        for k in (2,1,0):
            a=7+4*k
            line(3.4,a,-16-k*2,a+7,-11-k*2,a+4,-3-k*2,a,-2-k*2)
        line(4.1,6,-17,-4,-23,-14-gap,-11,-7-gap,2)
        curve(shade,(1.3,1),-7-gap,-10,-10-gap,-5,-7-gap,-2,-6-gap,0)
        curve(skin,(9,6),10,-20,8,-18,5,-17,1,-15)
        # Knitted mint cuff angled across the wrist.
        curve(ink,(6,6),9,-35,14,-32,20,-28,25,-25)
        curve('#74afa6',(4.7,4.7),9,-35,14,-32,20,-28,25,-25)
        curve('#b1e6d8',(1.3,1.3),8,-35,14,-31,20,-27,24,-25)
    else:
        line(4.6,7,-11,12+gap,-6,10+gap,2,2+gap,2)
        curve(skin,(5.1,4.6),6,-14,7,-11,9+gap,-9,9+gap,-7)
        curve(shade,(1.1,.75),3+gap,5,7+gap,5,11+gap,0,11+gap,-3)
        curve('#fff1e4',(1.6,2.1),2+gap,1,2+gap,0,4+gap,0,5+gap,0)

def caught(k,cy):
    # The palm and the tail share one grip point until the fingers open.
    reach=ease((k-2)/5)
    lift=ease((k-8)/5)
    release=ease((k-20)/4)
    fall=ease((k-21)/3)
    hold=lift*(1-fall)
    x=73+20*hold
    y=106-54*hold
    hx=73+20*lift+30*(1-reach)+23*release
    hy=106-54*lift-40*(1-reach)-21*release
    size=(.48+.52*reach)*(1-.83*release)
    gap=8*(1-ease((k-6)/2)+release)
    visible=2<k<23
    if hold>.1 and k<23:
        # Two little pellets tangled in the white fur, not a whole pile.
        oval(65,cy+21,10,7,milk)
        for dx,dy,w in ((-3,1,4.4),(4,3,3.1)):
            a,b=65+dx,cy+20+dy
            oval(a,b,w+.6,w,'#613e2b')
            oval(a,b-.7,w-.55,w-.9,'#97532b')
            oval(a-1,b-1.7,w*.31,w*.2,'#e0a264')
        if 12<=k<=19:
            for j in range(2):
                a=53+j*7
                b=cy+19-j*4-(k-12)*.83
                stroke('#8b9d52',(1.45,.5),a,b,a+5,b-5,a-5,b-6,a-1,b-11)
    if visible:hand(hx,hy,gap,size,False)
    # Root fixed to the rump. The tuft beyond the fingers hangs freely.
    cat.tail(64,cy+9,64+22*hold,cy+20-18*hold,x+5*hold,y-3+19*hold,x,y)
    stroke('#58413c',(5.6,4.5),x,y,x,y+3,x+1-2*hold,y+6-15*hold,x+2-10*hold,y+8-15*hold)
    if visible:hand(hx,hy,gap,size,True)

def glance(k,hx,hy):
    # Turn first, notice the hand, look away, blush and squeeze the eyes shut.
    t=k-13
    eyes=(.18,.66,.96,1,.87,.76,.14,.68,.68,.41,.07)
    shy=(.39,.12,0,.12,.42,.65,.78,.88,.92,.94,.97)
    gaze=(0,.7,1,1,.9,.5,0,-.7,-.85,-.75,0)
    angle=(7,0,-10,-13,-11,-7,-3,2,4,7,11)
    cat.head(hx,hy+shy[t]*4,angle[t],eyes[t],min(.92,t*.38,(10-t)*.55),shy=shy[t],gaze=gaze[t])
    if 17<=k<=22:
        a,b=hx+28,hy-18+2*(k-17)
        fill('#6ab9df',a,b,a-1,b+4,a-9,b+11,a,b+12,a+8,b+11,a+2,b+5,a,b)
        oval(a-1.3,b+8,1,1.6,'white')

def flee(k):
    # Run into the distance in three bounds. Forepaws land as the hind legs fold.
    start()
    if k<10:
        phase=k*pi/2
        stride=sin(phase)
        spring=(1-cos(phase))*.5
        y=74-6*spring
        nape(62+2*stride-5*(k==0),39-5*spring,0)
        for j in (-1,1):
            oval(64+27*j,60+j*7*stride,7,10,milk)
        oval(64,54,28,17,milk)
        oval(64,y,36-7*spring,26+4*spring,'#b59883')
        oval(64,y-5,34-6*spring,22+4*spring,'#d4bba5')
        for j in (-1,1):
            X=64+j*(22+17*(k==0)-6*spring)
            Y=97+10*j*stride+6*spring
            stroke('#765b50',(10,6),64+j*19,y+7,X,Y-18,X-j*6,Y-7,X,Y)
            oval(64+j*(22-5*spring),y+9,15,14,'#f1e5d7')
            oval(64+j*(23-5*spring),y+13,13,10,milk)
            oval(X,Y,8,6.5,milk)
            oval(X,Y+1,4,2.7,'#e79097')
            for z in (-1,0,1):oval(X+3.5*z,Y-2.5+abs(z),1.3,1.25,'#efacaa')
        cat.tail(64,y+7,72,y+25,89+18*stride,98-20*spring,78+24*stride,111-40*spring)

        n=round((1-.088*k)*128*S)
        layer=r.cat.resize((n,n),Image.Resampling.LANCZOS)
        start()
        r.cat.alpha_composite(layer,(round((64-2*k)*S-n/2),round((64-5*k)*S-n/2)))
    # Detached dust dissipates after the last pair of paws vanishes.
    for j in (-1,1):
        for i in range(3):
            a=k-i*2
            if 0<a<9:
                x=64-4*i+j*(17+3*a-4*i)
                y=103-11*i-1.8*a
                w=.6+5*sin(pi*a/9)
                oval(x,y,w,w*.7,'#fff5dc')
                oval(x+j*w*.7,y-w*.35,w*.66,w*.66,'#fff5dc')
                if a<6:oval(x+j*(w+5),y+4,w*.33,w*.33,'#ffedc8')
    if 2<=k<=6:
        for j in (-1,1):
            x=64-2*k+j*(49-k*3)
            stroke('#e7ac54',(.65,1.7),x,60-5*k,x+j,66-5*k,x+2*j,72-5*k,x+4*j,81-5*k)
    cat.outline()
    return r.cat.resize((128,128),Image.Resampling.LANCZOS)

def sploot(u,phase,awake,prank=None):
    s=sin(phase)
    bend=sin(u*pi)
    hx=43+19*u-12*bend
    hy=83-45*u-10*bend-15*(1-u)*awake
    turn=0 if prank is None else ease((prank-10)/5)
    if prank is not None and prank>21:turn*=1-.48*ease((prank-21)/2)
    hx-=20*turn
    hy+=6*turn
    if u>.70 and (prank is None or prank<13):nape(hx,hy,max(0,s)**5)
    oval(hx+3,hy+15,26,13,'#f3e6d8')
    oval(hx+3,hy+12,26,12,milk)
    # Hind paws slide sideways under rounded white breeches.
    cy=85-10*u-1.3*s
    cx=75-11*u
    spread=ease((u-.24)/.76)
    if prank==23:spread*=.91
    for j in (-1,1):
        X=cx+j*(12+31*spread)
        Y=100-2*u
        stroke('#765b50',(10,6),cx+j*16,cy+7,X-j*11,Y-5,X-j*9,Y,X,Y)
        oval(X,Y+1,10,5.7,'#ddc8b9')
        oval(X,Y,10,5.6,milk)
        for k in (0,3):
            oval(X+j*(4+k),Y+2-.25*k,1.4,1.45,'#eaa2a1')
    oval(cx,cy,31+8*u,19+7*u,'#b39986')
    oval(cx,cy-4,31+7*u,21+5*u,'#d4bba5')
    for j in (-1,1):
        def side(color,*p):
            fill(color,*[cx+j*v if i%2==0 else cy+v for i,v in enumerate(p)])
        side('#b59883',0,-25,14,-27,26,-13,29,-7,26,-8,24,-9,21,-9,29,-4,33,2,34,9,23,6,9,10,0,14)
        side('#d4bba5',0,-24,4,-20,3,-15,8,-12,5,-13,5,-14,4,-15,6,-8,6,-7,10,-6,6,-6,4,-7,0,-4)
        side('#f1e5d7',9,19,14,7,25,3,31,-5,44,4,43,18,32,21,24,18,20,20,16,24)
        side(milk,15,20,26,12,30,14,32,9,34,10,34,11,34,12,37,11,38,7,38,7,40,15,35,20,31,20,24,17,21,20,15,20)
    # The tail grows from the centre of the pelvis, with delayed tip flick.
    if prank is not None:
        if prank>=13:glance(prank,hx,hy)
        caught(prank,cy)
    else:
        cat.tail(cx+17*(1-u),cy+9,cx+20*(1-u),cy+18,77+18*(1-u)+6*s,105,
                 107-34*u+11*s,99+14*u+cos(phase)*u)
    if u<=.70:
        resting_head(hx,max(46,hy),6+20*bend,.91,1 if awake or bend>.45 else 0)

def pose(i):
    scene,k=divmod(i,36)
    if scene==3:
        if k>=24:return flee(k-24)
        start()
        sploot(1,k*pi/8,False,k)
        return finish()
    stage,f=divmod(k,12)
    if stage==0 and f==0:return r.pose(6,0,2)
    if stage==2 and f==11:return r.pose(0,0,2)
    u=ease(f/11) if stage==0 else 1 if stage==1 else 1-ease(f/11)
    start()
    args=(u,f*pi/6 if stage==1 else 0,stage==2)
    (pillow,basin,sploot,None,knead,scratch)[scene](*args)
    return finish()

def preview(atlas):
    frames=[]
    for f in range(12):
        page=Image.new('RGB',(600,170),'#f6ead7')
        for i,bg in enumerate(['#f6ead7','#dfeef8','#e3ece2']):
            page.paste(bg,(200*i,0,200*i+200,170))
            x,y=f*128,(i*3+1)*128
            tile=atlas.crop((x,y,x+128,y+128)).resize((184,184),Image.Resampling.LANCZOS)
            page.paste(tile,(200*i+8,-12),tile)
        frames.append(page)
    frames[0].save(work/'qiuqiu-demo.gif',save_all=True,append_images=frames[1:],loop=0,duration=160)
    frames[0].save(work/'qiuqiu-sample.png')
    review=Image.new('RGB',(960,6*80),'#d4e5ef')
    for i in range(3):
        for k in range(24):
            x,y=(k%12)*128,(3*i+2*(k//12))*128
            tile=atlas.crop((x,y,x+128,y+128)).resize((80,80))
            review.paste(tile,(k%12*80,(i*2+k//12)*80),tile)
    review.save(work/'qiuqiu-check.png')
    frames=[]
    grid=Image.new('RGB',(768,768),'#e3ece2')
    for f in range(36):
        page=Image.new('RGB',(256,256),'#e3ece2')
        x,y=f%12*128,(9+f//12)*128
        tile=atlas.crop((x,y,x+128,y+128))
        grid.paste(tile,(128*(f%6),128*(f//6)),tile)
        tile=tile.resize((244,244),Image.Resampling.LANCZOS)
        page.paste(tile,(6,6),tile)
        frames.append(page)
    grid.save(work/'qiuqiu-prank.png')
    frames[0].save(work/'qiuqiu-prank-152.gif',save_all=True,append_images=frames[1:],loop=0,
                   duration=[100]*12+[130]*12+[60,70]*5+[60,250])

    frames=[]
    sample=Image.new('RGB',(768,512),'#e2eff1')
    for k in range(24):
        page=Image.new('RGB',(464,222),'#fce8e4')
        page.paste('#e2eff1',(232,0,464,222))
        for i in range(2):
            x,y=128*((k if i else k//2)%12),128*(13+i*3)
            tile=atlas.crop((x,y,x+128,y+128))
            if k<12:
                view=atlas.crop((k*128,y,k*128+128,y+128))
                sample.paste(view,(128*(k%6),128*(i*2+k//6)),view)
            tile=tile.resize((222,222),Image.Resampling.LANCZOS)
            page.paste(tile,(5+232*i,0),tile)
        frames.append(page)
    sample.save(work/'qiuqiu-paws-check.png')
    frames[0].save(work/'qiuqiu-paws.gif',save_all=True,append_images=frames[1:],loop=0,duration=80)


KEYS = ('book','basin','sploot','prank','knead','scratch')
