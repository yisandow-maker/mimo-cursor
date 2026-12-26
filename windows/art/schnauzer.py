"""Schnauzer rig. Poses share Mimo timing but use a dog's gait, folded ears and docked plume."""
from math import sin,cos,pi
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import draw as r
from plush import bunny
from draw import blank,oval,fill,stroke,spin,tau,S

coal='#30313b'
pepper='#50535d'
salt='#e8dfd1'
white='#fff9ed'
ash='#b0adb0'
dark='#21202a'
pink='#ff8799'

def start():
    r.cat=blank()
    r.d=ImageDraw.Draw(r.cat)

def finish(mirror=False,air=0,letter=None):
    im=blank()
    r.d=ImageDraw.Draw(im)
    oval(66,111,35-9*air,4,(22,21,31,55-int(26*air)))
    im=im.filter(ImageFilter.GaussianBlur(S*2.4))
    mask=r.cat.getchannel('A').resize((256,256))
    for color,width in (('#fffefa',13),(dark,5)):
        rim=Image.new('RGBA',im.size,color)
        rim.putalpha(mask.filter(ImageFilter.MaxFilter(width)).resize(im.size))
        im.alpha_composite(rim)
    im.alpha_composite(r.cat)
    if mirror:im=ImageOps.mirror(im)
    r.d=ImageDraw.Draw(im)
    if letter=='sleep':
        for j in range(2):
            x,y= (68+10*j,42-10*j)
            r.typeat(128-x if mirror else x,y,'z' if not j else 'Z',12,coal,border=1)
    elif letter=='bark':
        x=79 if mirror else 49
        oval(x,15,28,11,coal)
        oval(x,15,26,9,white)
        r.typeat(x,15,'WOOF!',11,coal)
        oval(x,28,2,2,coal)
    return im.resize((128,128),Image.Resampling.LANCZOS)

def face(x,y,turn=.5,tilt=0,blink=False,pant=0,ear=0,away=0):
    layer=blank()
    r.d=ImageDraw.Draw(layer)
    def fur(color,*pts):
        fill(color,*[x+j*v if i%2==0 else y+v for i,v in enumerate(pts)])
    oval(x,y-2,25,22,coal)
    oval(x,y-4,24,20,pepper)
    # Pepper fringe and two low, folded triangles.
    fill(pepper,x-17,y-16,x-11,y-24,x-7,y-23,x-9,y-27,
         x-5,y-26,x-3,y-25,x-2,y-22,x+1,y-26,x+4,y-24,x+5,y-27,
         x+8,y-24,x+5,y-22,x+15,y-19)
    for j in (-1,1):
        e=ear*j
        fur(dark,13,-18,18,-24-e,28,-21-e,31,-17-e,31,-12-e,28,-5-e,24,-5-e,20,-6,17,-12,13,-18)
        fur('#777984',12,-17,18,-25-e,27,-21-e,30,-17-e,25,-19-e,19,-13,19,-9,17,-13,15,-16,12,-17)
        fur(coal,14,-17,20,-22-e,25,-18-e,29,-16-e,28,-14,24,-8,21,-7)
    if away:
        # The dog's ears remain visible as the muzzle goes round the far side.
        if away>=1:
            r.cat.alpha_composite(spin(layer,tilt,x,y))
            r.d=ImageDraw.Draw(r.cat)
            return
        back=layer
        layer=blank()
        r.d=ImageDraw.Draw(layer)
        turn-=away*.35
    x-=6*(1-turn)
    for j in (-1,1):
        dx=x+j*(10+turn)
        oval(dx,y,9.4,9.5,coal)
        # Arched tufts with pale tips, no drawn brow line.
        fur(ash,3,-9,2,-19,15,-18,20,-9,14,-12,10,-7,5,-7)
        fur(white,4,-9,4,-17,13,-16,18,-11,11,-13,8,-7,4,-9)
        if blink:
            stroke(salt,1,dx-4,y,dx-2,y-3,dx+2,y-3,dx+4,y)
        else:
            oval(dx,y,4.55,5.2,'#17151b')
            oval(dx,y+1,3.7,3.75,'#754f3e')
            oval(dx-.3,y-.7,3.45,4.05,'#141319')
            oval(dx-1.3,y-2.1,1.7,1.7,'white')
    # Broad two-tone whiskers and a square, tufted beard.
    x-=2*(1-turn)
    oval(x,y+12,18,14,'#c9baaa')
    oval(x,y+12,16.5,13.4,salt)
    oval(x,y+13,8.2,2+5*pant,'#452e32')
    if pant:
        stroke('#b45161',5.25,x,y+15,x,y+16,x,y+16,x,y+15+8*pant)
        stroke(pink,4.55,x,y+15,x,y+16,x,y+16,x,y+15+7.6*pant)
        stroke('#db6179',.55,x,y+15,x,y+15,x,y+16,x,y+16+3.5*pant)
    for j in (-1,1):
        fur(salt,0,5,10,1,23,6,22,17,21,16,20,15,19,15,
            19,18,17,20,14,21,10,19,7,14,0,14)
        fur(white,0,5,8,1,20,6,20,14,18,12,15,12,16,16,11,15,9,11,0,13)
    fill('#16141b',x-6,y+6,x-6,y+2,x+6,y+2,x+6,y+6,x+6,y+12,x-6,y+12,x-6,y+6)
    oval(x-1.8,y+4.8,2.2,.92,'#76757c')
    if away:
        # Foreshorten the features about the left cheek as the head turns.
        pivot=(x+8*(1-turn)-22)*S
        scale=1+.85*away
        view=layer.transform(layer.size,Image.Transform.AFFINE,
            (scale,0,pivot*(1-scale)+38*S*away**2,0,1,5*S*away),Image.Resampling.BICUBIC)
        view.paste((0,0,0,0),(0,0,round(pivot-5*S),view.height))
        back.alpha_composite(view)
        layer=back
    r.cat.alpha_composite(spin(layer,tilt,x+8*(1-turn),y))
    r.d=ImageDraw.Draw(r.cat)

def tail(x,y,wag):
    a=.68+.58*wag
    dx=x+19*sin(a)
    dy=y-19*cos(a)
    stroke(coal,(6,7),x,y,x+4,y-6,dx,dy+4,dx,dy)
    oval(dx,dy,7.3,7.6,pepper)
    oval(dx-2,dy-3,4.5,3.6,'#70727b')

def leg(x,y,px,py,far=False,bend=0):
    # Rounded pale furnishings cover the lower leg.
    mx=(x+px)*.5+bend
    my=(y+py)*.5
    stroke(dark if far else coal,(8.4,7.2),x,y,mx,my,mx,my,px,py)
    stroke(ash if far else salt,(7.3,7.7),mx,my,mx,my,px,py-3,px,py)
    oval(px-1,py,8.5,6.2,'#d4cdca' if far else white)
    for dx in (-4,0):
        stroke('#a49e99',.5,px+dx,py+4,px+dx,py+4,px+dx,py+3,px+dx+.6,py+2.6)

def harness(x,y):
    stroke('#242531',4,x-8,y-2,x-2,y+12,x+9,y+9,x+16,y-3)
    stroke('#ee786a',2.75,x-8,y-2,x-2,y+12,x+9,y+9,x+16,y-3)
    oval(x+2,y+8,3.8,4,'#b85536')
    oval(x+2,y+7,3.1,3.1,'#ffc469')

def seated(wag,lie=0):
    # Lower the shoulders while the elbows slide forward under the beard.
    tail(86+2*lie,87+7*lie,wag*(1-.6*lie))
    oval(71,86+4*lie,23+4*lie,21-4*lie,coal)
    oval(79,87+4*lie,15,17-3*lie,pepper)
    oval(79,102,13,6-2*lie,salt)
    stroke(pepper,(18,21),52,65+22*lie,54,82+6*lie,58,84,66,87)
    leg(46,74+12*lie,39-12*lie,103,True)
    oval(53,81+8*lie,12,13,ash)
    oval(52,79+8*lie,11,12,salt)
    leg(62,75+10*lie,60-12*lie,105)
    harness(48,72+14*lie)

def text_pose(x,y,px,py,reach,down,lean,blink,angle,wag):
    tail(90,94,wag)
    oval(74,95,23,20,pepper)
    oval(81,109,13,6,salt)
    leg(67,89,65,110)
    harness(57,90)
    elbow=48-21*reach-10*sin(pi*reach)
    mid=100-(2 if down else 22)*reach
    stroke(coal,(9,8),54,90,50,97,elbow,mid,elbow,mid)
    stroke(salt,(7,8),elbow,mid,elbow-7,mid,px,py+6*reach,px,py)
    face(x+3,y-9,.5,angle,blink<.4,.32*(1-reach))
    oval(px,py,8,8,white)
    if reach>.3:
        from silver import pads
        pads(px,py,min(1,(reach-.3)*2))

def toy(x,y,angle,flop=0,scale=.9):
    if scale<.04:return
    size=round(80*S*scale)
    r.cat.alpha_composite(bunny(size,angle,flop),(round(x*S-size/2),round(y*S-size/2)))

def ease(u):
    u=max(0,min(1,u))
    return u*u*(3-2*u)

def nest(u,breath=0,wake=False,mirror=False,asleep=False):
    # Draw the back bolster first. Reach out, hook the rabbit with a paw,
    # then draw both paws and the chin in over the front of the cushion.
    start()
    back=ease(2*u)
    pull=ease((u-.19)/.64)
    tuck=ease((u-.52)/.48)
    if back:
        oval(65,100-9*back,55*back,22*back,'#3b615d')
        oval(65,99-9*back,53*back,21*back,'#99c1aa')
        oval(65,102-8*back,47*back,14*back,'#5c8d83')
        oval(65,103-7*back,44*back,12*back,'#edd4af')
    tail(85,87+3*pull,.4*(1-u)-.7*pull)
    oval(74,84+3*pull,24+4*pull,22-5*pull,coal)
    oval(81,85+3*pull,15+3*pull,17-2*pull,pepper)
    stroke(pepper,19,52+9*pull,67+14*pull,53,80,62,87,69,86)
    tx=32+22*pull
    ty=99-6*pull+breath*.4
    leg(47,74+7*pull,40-18*sin(pi*u)+6*pull,102-9*pull,True)
    if back:
        oval(65,108-3*back,53*back,12*back,'#405f60')
        oval(65,106-3*back,52*back,11*back,'#82ad9e')
        oval(65,103-3*back,50*back,8*back,'#b9d8b8')
        oval(65,100-3*back,45*back,6*back,'#f7dfb9')
    hx=46-7*sin(pi*u)+11*pull
    hy=51+11*ease(u*2.4)+4*tuck+breath
    face(hx,hy,.94,4+10*tuck,u>.82 and not wake,.52*(1-u),.4*breath)
    toy(tx,ty,74+11*pull,0,.79*ease(u*4))
    leg(68+6*pull,76+6*pull,60-14*sin(pi*u)+6*pull,105-9*pull)
    if pull:
        oval(68,109,4,2.4,'#548675')
        for j in [-1,0,1]:oval(68+4*j,105+abs(j),1.35,1.55,'#548675')
    return finish(mirror,letter='sleep' if asleep else None)

def tug(i,amount=1):
    # A pair of head shakes, then hold the toy out and wait for a tug.
    start()
    t=tau*i/48
    shake=sin(2*t)*(.5+.5*cos(t-pi*.85))
    lean=sin(t)**2
    k=amount
    x=57+16*shake*k
    y=72-27*k+6*lean*k
    tilt=17*shake*k
    tail(88,83-10*k,.95*sin(4*t))
    leg(82,80,78,103,True)
    leg(50,78,35-6*lean,101,True)
    stroke(pepper,(18,16),51+7*shake,79+2*lean,65,75,72,72,87,78-6*k)
    leg(91,77-4*k,96,105)
    harness(52+7*shake,74)
    leg(64+6*shake,77,57-6*lean,105)
    face(x,y,1,tilt,abs(shake)>.86,0,3*cos(t*2))
    # Tilt about the scarf, keeping the grip directly under the muzzle.
    bite=tilt*pi/180
    tx=x+21*sin(bite)
    ty=y+21*cos(bite)
    toy(tx,ty,91+24*shake+5*sin(t),cos(2*t-.55),.8)
    if i in (36,37,38,39,40,41,42):
        for j in [-1,1]:
            stroke('#f49043',1.4,90,39+4*j,92,39+5*j,93,39+6*j,96,39+7*j)
    return finish()

def special(row,i):
    phase=(row-24)//2
    if not row%2:
        if not phase:return tug(i*4)
        if phase==1:
            if i<4:return nest(1-i*.04,wake=i>0)
            return tug(0,ease((i-4)/7))
        if i<6:return tug(0,1-ease(i/5))
        if i==11:return pose(0,0)
        u=ease((i-5)/6)
        start()
        seated(.35*u,1-u)
        face(57-14*u,72-26*u,1,3*u,False,u*.6)
        toy(57-27*u,93+9*u,91-22*u,0,.8*(1-u))
        return finish()
    if phase:
        f=i if phase==1 else 11-i
        if f<4:
            if phase==1:return pose(5,11-f*3)
            return pose(0,0) if not f else pose(7,11-2*f)
        k=ease((f-3)/8)
        t=0
    else:
        k=1
        t=tau*i/12
    start()
    seated(.85*sin(t*2)*k)
    # Listening: one ear cocks before the head follows.
    tilt=21*sin(t)*k
    face(48+4*sin(t),48+5*(1-k),1,tilt,i==6 and not phase,.16+.32*max(0,cos(t)),4*k*cos(t))
    if abs(tilt)>10:
        r.typeat(91,29,'?',18,'#e47a3c',border=1.8)
    return finish()

def chase(i):
    # Project a curved spine onto the floor. Positive depth is towards the
    # viewer. Each paw runs on its own radius, and the head leads the hips.
    start()
    a=tau*i/48+1.45
    beat=4*a
    def project(angle,radius,z):
        return 64+radius*cos(angle),83+.64*radius*sin(angle)-z
    def point(offset,height,radius=25):
        return project(a-offset,radius,height+1.8*cos(beat-offset))
    def foot(rear,side):
        offset=2.38 if rear else .72
        step=beat+rear*1.55+side*pi/2
        x,y=point(offset,13)
        px,_=project(a-offset+.33*sin(step),25+side*7,0)
        py=99+.32*(25+side*7)*sin(a-offset+.33*sin(step))-8*max(0,cos(step))
        leg(x,y,px,py,side<0,-3*cos(a-offset) if rear else 0)
    def body():
        for j in range(18,-1,-1):
            x,y=point(.42+j*.12,19,22)
            oval(x,y,15,15,pepper)
        x,y=point(.64,20)
        if sin(a-.64)>-.3 and cos(a+.40)>-.5:harness(x-2,y)
    def plume():
        x,y=point(2.56,22)
        tx,ty=point(3.42+.21*sin(beat),33,29)
        stroke(coal,(6,7),x,y,x,y-9,tx,ty+4,tx,ty)
        oval(tx,ty,7,7,pepper)
        oval(tx-2,ty-3,4.4,3.5,'#7d8089')
    def look():
        x,y=point(0,31,25)
        # Turn the face in towards the tail, keeping the chin below the eyes.
        yaw=a+.40
        right=sin(yaw)<0
        if right:x=128-x
        layer=r.cat
        start()
        face(x,y,1-1.05*abs(sin(yaw)),9+4*sin(beat),False,.78,2*sin(beat),
             max(0,min(1,-cos(yaw)*1.26)))
        layer.alpha_composite(ImageOps.mirror(r.cat) if right else r.cat)
        r.cat=layer
        r.d=ImageDraw.Draw(layer)
    for rear in (False,True):
        foot(rear,-1)
        if sin(a-(2.38 if rear else .72))<0:foot(rear,1)
    if sin(a-2.6)<0:plume()
    body()
    for rear in (False,True):
        if sin(a-(2.38 if rear else .72))>=0:foot(rear,1)
    if sin(a-2.6)>=0:plume()
    look()
    return finish()

def pose(row,i,mirror=False,length=0):
    start()
    t=tau*i/12
    s,c=sin(t),cos(t)
    air=0
    letter=None
    if row==5:return nest(ease(i/11),mirror=mirror)
    if row==6:return nest(1,1.45*s,mirror=mirror,asleep=True)
    if row==7:return nest(1-ease(i/7),wake=True,mirror=mirror)
    if row in (3,4):
        seated(.58*s)
        y=51+1.4*s
        face(46,y,.92,4,row==3 and i==9,.65+.23*s,s)
        if row==4:
            for j in range(8):
                a=j*tau/8
                v=115+20*((j-i)%8)
                oval(46+7*cos(a),y-15+7*sin(a),2.2,2.2,(v,v,v))
    elif row==15:
        return chase(i*4)
    elif row==11 and i>=4:
        oval(69,76,26,22,pepper)
        tail(86,76,-.6)
        leg(78,75,74,91)
        face(48,73,.65,18,True)
        center=64,73
        angle=(46,104,152,180,181,155,90,26)[i-4]
        r.cat=spin(r.cat,angle,*center)
        if row==11:
            for j in range(3):
                r.typeat(40+23*j,20+5*sin(t+j),'✦',12,'#ffa42c','seguisym.ttf',1)
    else:
        run=row==2
        bow=0
        jump=0
        land=0
        wag=sin(2*t)
        pant=.65+.2*s
        if row==13:bow=.85+.12*s
        if row==18:
            def progress(a,b):
                u=max(0,min(1,(i-a)/(b-a)))
                return u*u*(3-2*u)
            bow=progress(0,10)-progress(31,37)
            jump=progress(31,37)-progress(45,51)
            land=progress(43,48)-progress(48,59)
            u=max(0,min(1,(i-32)/14))
            air=4*u*(1-u)
            pant*=1-bow
        if row==12:wag=sin(3*t)
        swipe=(0,.1,.44,.86,1,.92,.7,.46,.2,.06,0,0)[i] if row in (8,9,10) else 0
        bob=3*cos(t*2)-5 if run else (1.4*cos(2*t) if row==1 else s if row!=18 else 0)
        shoulder=48-4*bow-4*jump
        sy=73+bob+19*bow-17*air+18*land
        hip=84+2*bow+3*jump
        hy=73+bob-5*bow-17*air+7*land
        headY=44+bob+31*bow+28*land-11*air+6*run
        headX=42-3*bow-3*jump
        tail(hip+3,hy-5, wag*.82)
        for side in (-1,1):
            if side==1:
                stroke(pepper,(16,16),shoulder,sy,58,sy+3,hip-8,hy+1,hip,hy)
                oval(shoulder+3,sy-5,16,17,pepper)
                oval(hip,hy,15,16,pepper)
                oval(shoulder+2,sy,14,16,ash)
                harness(shoulder-2,sy-3)
            for rear in (True,False):
                x,y=(hip,hy) if rear else (shoulder,sy)
                fx=x+side*7
                fy=102+side*2
                if row==1:
                    dx,lift=r.walk_foot(i/12,side,rear,length or 17)
                    fx+=dx
                    fy-=lift
                if run:
                    phase=t+side*.47+pi*rear
                    fx+=16*sin(phase)
                    fy+=min(0,bob)-14*max(0,cos(phase))
                if rear:
                    fx+=6*bow+13*jump
                    fy-=air*24
                else:
                    fx-=16*bow+18*jump+11*land
                    fy-=air*30
                    if row==10 or (row==8 and side>0) or (row==9 and side<0):
                        fx-=swipe*(23+side*4)
                        fy-=swipe*(16 if row==10 else 12)
                leg(x+side*6,y,fx,fy,side<0,-5 if rear else 1.5)
        if row==14:
            letter='bark'
            headY+=15
            pant=.12+.88*abs(s)
        tilt=4+3*s if row!=12 else 13*s
        face(headX,headY,.88 if row in (0,12,14) else .25,tilt,
             row==12 or (row==0 and i==9) or (row==18 and i in (47,48)),pant,2*s)
        if row==12:
            r.typeat(90,30-6*s,'♥',16,'#fc6979','seguisym.ttf',1.2)
        if swipe>.75:
            for j in (-1,0,1):
                stroke('#f3952d',1.5,14,95+6*j,14,95+6*j,10,95+9*j,8,95+9*j)
    return finish(mirror,air,letter)
