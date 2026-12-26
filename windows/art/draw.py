"""Generate the Mimo animation sprites from a hand-authored Bezier rig. No input images."""
from pathlib import Path
from math import sin,cos,pi,exp,hypot
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops,ImageOps
import sys
base=Path(__file__).resolve().parents[2]
work=base/'work'/'windows'
out=base/'result'
if __name__=='__main__':
    for folder in (work,out/'预览',out/'指针',base/'_control'):
        folder.mkdir(parents=True,exist_ok=True)
S=3
N=128
tau=pi*2
def pt(x,y):return (round(x*S),round(y*S))
def box(x,y,w,h):return pt(x-w,y-h)+pt(x+w,y+h)
def blank():return Image.new('RGBA',(N*S,N*S))
def oval(x,y,w,h,c):
    d.ellipse(box(x,y,w,h),fill=c)
def path(*p):
    xy=[p[:2]]
    for i in range(2,len(p),6):
        a,b=xy[-1];c,e,f,g,h,k=p[i:i+6]
        for j in range(1,17):
            t=j/16;r=1-t
            xy.append((a*r**3+3*c*r*r*t+3*f*r*t*t+h*t**3,b*r**3+3*e*r*r*t+3*g*r*t*t+k*t**3))
    return xy
def fill(c,*p):d.polygon([pt(*q) for q in path(*p)],fill=c)
def stroke(c,r,*p):
    xy=path(*p)
    if type(r)==tuple:
        for i,(x,y) in enumerate(xy):
            t=i/(len(xy)-1);w=r[0]+t*(r[1]-r[0])
            if i:
                u,v=xy[i-1]
                d.line([pt(u,v),pt(x,y)],fill=c,width=round(2*w*S))
            oval(x,y,w,w,c)
    else:
        d.line([pt(*q) for q in xy],fill=c,width=round(2*r*S),joint='curve')
        for x,y in (xy[0],xy[-1]):oval(x,y,r,r,c)
def typeat(x,y,text,size,color='white',font='segoeuib.ttf',border=0):
    f=ImageFont.truetype('C:/Windows/Fonts/'+font,round(S*size))
    d.text(pt(x,y),text,font=f,fill=color,anchor='mm',stroke_width=round(S*border),stroke_fill='#fffef8')
def spin(layer,angle,x,y):
    return layer.rotate(angle,Image.Resampling.BICUBIC,center=pt(x,y)) if angle else layer
def head(x,y,angle=0,eye=1,face=0,mouth=0):
    global d
    lay=blank();d=ImageDraw.Draw(lay)
    # face coordinate origin at the midpoint of the two pupils
    x+=4*(1-face)
    fill(fur,x-22,y-4,x-23,y-15,x-19,y-30,x-15,y-36,x-12,y-41,x-10,y-37,x-5,y-27,
         x-3,y-23,x+1,y-24,x+4,y-24,x+7,y-24,x+10,y-35,x+13,y-35,
         x+17,y-36,x+22,y-18,x+22,y-9,x+23,y+4,x+15,y+13,x+1,y+13,x-13,y+13,x-22,y+8,x-22,y-4)
    stroke(accent,.85,x+18,y+1,x+16,y+6,x+13,y+8,x+10,y+9)
    if orange:
        for j in [-1,0,1]:
            stroke(stripe,(2,.4),x+j*6,y-22,x+j*6,y-20,x+j*5,y-16,x+j*5,y-14+2*(j==0))
        stroke(stripe,(1.8,.2),x+19,y-5,x+17,y-5,x+14,y-4,x+13,y-3)
        stroke(stripe,(1.6,.2),x+19,y,x+17,y-1,x+15,y+1,x+13,y+1)
    x-=7*(1-face)
    for j in [-1,1]:
        X=x+j*(7.6+face*1.25);Y=y+j*(1-face)*1.4
        w=4.9-(1-face)*(1.75 if j<0 else .22)
        if eye>.23:
            oval(X,Y,w+1,5.9*eye,rim)
            oval(X+.15,Y,w-1.05,max(.4,5.85*eye-2.1),'#100e13')
        else:
            q=3.7 if eye>=0 else -4.7
            stroke(rim,1.18,X-w,Y,X-w*.52,Y+q,X+w*.52,Y+q,X+w,Y)
    if mouth:
        oval(x,y+6,3.8,5*mouth,'#631933');oval(x,y+7,2.7,3.6*mouth,'#ff8797')
    cat.alpha_composite(spin(lay,angle,x,y))
    d=ImageDraw.Draw(cat)
def arm(x,y,X,Y,c,bend=0,r=6):
    if fur=='#d0d5db' and c!=accent:
        c='#dce1e8' if c==dim else '#fffefa'
    if fur=='#d3bda8' and x<=57 and c!=accent:
        c='#eee1d5' if c==dim else '#fffbf4'
    stroke(c,(r+2,r),x,y,x+bend,y+(Y-y)*.4,X+bend*.3,Y-(Y-y)*.22,X,Y)
    if fur=='#d3bda8' and x>57 and c!=accent:
        stroke('#e7dcd2' if c==dim else '#fffbf4',(r+.6,r+.3),.38*x+.62*X,.38*y+.62*Y,X,Y,X,Y,X,Y)
def stripes(x,y):
    if orange:
        for a in range(3):
            stroke(stripe,(2,.4),x+7*a,y,x+7*a+2,y+3,x+7*a+2,y+7,x+7*a+1,y+10-(a==1)*3)
def walk_foot(t,side,rear,length):
    # The cat faces left. During stance the paw moves back relative to the
    # torso at a constant rate. It returns in a shorter arc with a soft landing.
    # Stagger each hind paw ahead of the forepaw on the same side.
    u=(t+(.5 if side<0 else 0)+(.21 if rear else 0)+.30)%1
    if u<.60:
        return length*(u/.30-1),0
    v=(u-.60)/.40
    swing=v*v*(3-2*v)
    return length*(1-2*swing+v*(1-v)*(1-2*v)),sin(tau*.5*v)**2*(4.4+.38*length)

def pounce(i,rag,facepic,tail,bib):
    # One 60-frame leap. Plant the front paws first, then fold the haunches
    # and shift the hips over alternate back feet without moving the gaze.
    def ease(a,b):
        u=max(0,min(1,(i-a)/(b-a)))
        return u*u*(3-2*u)
    low=ease(0,10)-ease(31,37)
    tense=ease(9,12)-ease(29,33)
    twist=sin(tau*(i-10)/10.5)*tense
    load=ease(27,32)-ease(32,37)
    land=ease(42,47)-ease(49,59)
    stretch=ease(31,37)-ease(44,51)
    toes=ease(31,36)-ease(50,59)
    kick=ease(34,39)-ease(42,49)
    t=max(0,min(1,(i-32)/14))
    arc=4*t*(1-t)
    # Shoulders leave the ground a little before the rear paws.
    x=40-4*low+3*load-3*stretch-4*land
    y=60+23*low+3*load-9*arc+6*stretch+24*land
    hx=76+6*low+8*twist+4*load+7*stretch+3*land
    hy=77-6*low-3*abs(twist)+9*load-17*arc+11*land
    sx=x+12;sy=78+12*low-19*arc+11*land
    # Tail tip trails the hips. Keep the plume clear of the ears.
    tx=94+5*low-14*sin(tau*(i-12)/10.5)*tense+17*stretch+6*land
    ty=29+7*low+5*twist+25*stretch+14*land-7*load
    pathargs=(hx+7,hy, hx+24,hy-9, min(113,tx+10),ty+16,tx,ty)
    if rag:tail(*pathargs)
    else:stroke(fur,(5.8,1.85),*pathargs)
    if orange:
        curve=path(*pathargs)
        for k in (5,9,13):
            a,b=curve[k];c,e=curve[k+1]
            stroke(stripe,5.8-k*.25,a,b,a,b,c,e,c,e)
    for j in (-1,1):
        color=dim if j<0 else fur
        px=72+j*8+6*low+28*kick+6*land
        py=98+j*1.8-23*kick-3*max(0,j*twist)
        arm(hx+j*5,hy+3,px,py,color,4-11*low)
    # Back and breast overlap behind the nearest leg and fluffy neck.
    stroke(fur,(15,17),sx,sy,sx+9,sy-4,hx-11,hy-5,hx,hy)
    oval(hx,hy,16+2*low,16,fur)
    stripes(hx-11,hy-14)
    if rag:oval(hx-6,hy+5,16,10,'#eef1f5' if fur=='#d0d5db' else '#eee0d1')
    for j in (-1,1):
        fx=50+j*7-17*low-(26+j)*toes
        fy=103+j*2-(23-3*j)*arc-4*stretch+2*land
        if rag:
            fx-=(5+2*j)*arc
            fy+=6*arc
        arm(sx+j*4,sy,fx,fy,dim if j<0 else fur,2+3*low,6.5)
    if rag:bib(x+6,y,max(low,land,.82*arc)*.96)
    facepic(x,y,4-8*low-7*land+4*arc,0 if 47<=i<=48 else 1+.12*tense,.15)
    return arc

def pose(row,i,ginger=False,face_right=False,walk_length=0):
    global cat,d,orange,fur,dim,accent,rim,stripe
    if ginger==4:
        from schnauzer import pose as dog_pose
        return dog_pose(row,i,face_right,walk_length)
    from plume import tail,bib,outline,head as fluffy
    rag=ginger in (2,3)
    if ginger==3:
        from silver import tail,bib,outline,head as fluffy
    facepic=fluffy if rag else head
    orange=ginger==1
    fur,dim,accent,rim=('#f49a41','#d3752f','#df7c33','#fff3d1') if orange else ('#0c0b10','#07070a','#232127','#f6d184')
    if rag:fur,dim,accent='#d3bda8','#b6a097','#887368'
    if ginger==3:fur,dim,accent='#d0d5db','#a3aaba','#737887'
    stripe='#ba5a24'
    cat=blank();d=ImageDraw.Draw(cat)
    t=i/12;a=t*tau;s=sin(a);c=cos(a);eye=1;ang=0;face=.15
    k=0;up=0;ground=105
    if row==0 and i==9:eye=0
    if row==18:
        up=pounce(i,rag,facepic,tail,bib)
    elif row in (3,4,5,6,7):
        k=1 if row==6 else max(0,min(1,(i-2)/6)) if row==5 else max(0,1-i/4) if row==7 else 0
        up=sin(max(0,(i-4)/7)*pi) if row==7 else 0
        b=s*1.3
        x=44+2*k;y=63+27*k+b-16*up
        if rag:tail(74,93-5*k,86,102-6*k-18*up,101-6*up,102-9*k-53*up,112-15*k-27*up,97+5*s-7*k-80*up)
        else:stroke(dim,(5,1.85),74,93-5*k,86,102-6*k,103,102-9*k,113-15*k,97+5*s-7*k)
        fill(fur,42,62+20*k,49,47+30*k,84,61+14*k,86,89,88,105,78,106,63,106,35,106,23,99,42,62+20*k)
        oval(62,89+2*k,23+6*k,17-2*k,fur)
        stripes(66,72+7*k)
        stroke(dim,1.1,46,85+9*k,46,89+7*k,44,95,46,99)
        if up>.25:
            arm(47,77,36,100,dim)
            arm(55,77,47,102,fur)
            if not rag:stroke(fur,(5,2),76,89,94,72,89,41,84,12+30*(1-up))
        if rag:
            for j in (-1,1):oval(48+8*j,100,7.8,6.6,'#fffbf4')
            bib(x,y,k)
        facepic(x,y,3+s*2+9*k-6*up,0 if k>.65 else 1,.88)
    elif row==15:
        oval(65,78,30,27,fur)
        if ginger==3:tail(89,78,95,99,68,110,49,96)
        else:stroke(dim,4,89,78,95,99,68,110,49,96)
        stripes(62,53)
        facepic(51,87,20,1,.25)
        cat=cat.rotate(360*t,Image.Resampling.BICUBIC,center=pt(63,77),translate=pt(0,-6*max(0,s))) if rag else spin(cat,360*t,63,77)
    elif row==11 and i>=4:
        # Tumble onto the back, then spring up.
        oval(67,82,27,13,fur)
        if rag:tail(83,82,98,78,102,85,111,73+6*s)
        else:stroke(fur,(5,1.7),83,82,103,78,104,85,115,73+6*s)
        for j in range(2):
            arm(63+15*j,83,58+23*j,61+5*sin(2*a+3*j),dim if j else fur,4,5)
        facepic(49,82,103+9*c,1,.4)
        if rag and i>=10:cat=cat.transform(cat.size,Image.Transform.AFFINE,(1,0,-4*S,0,1,8*S))
        cat=spin(cat,(-85,-46,-18,0,0,0,8,16)[i-4],74 if i==4 else 65,76 if i==4 else 80)
    else:
        running=row==2; walking=row==1
        step=s if walking or running else 0
        reach=1 if row==13 else 0
        if row==7:reach=.7
        h=1.2*s
        if running:h=5*cos(a*2)-6
        if walking:h=3*cos(a*2)
        if walk_length:
            # Smaller steps carry less weight shift. The shoulders lead the hips.
            h=(.55+.085*walk_length)*cos(a*2-.35)
            step=s*walk_length/18
        if row==11:h=-5
        if row==12:eye=-1;h=2*sin(2*a)
        if row==14:eye=-1 if 2<=i<=8 else 1
        if row in (8,9,10):reach=[0,0,.05,.35,.78,1,.85,.7,.5,.2,0,0][i]
        bx=67+3*reach;by=77+h-6*reach
        x=40-3*reach+2*step;y=60+26*reach+h
        tx=94+7*s;ty=17+4*c
        if row==0:ty+=12
        if row==8 and i<3:ty+=14
        if running:tx=115;ty=38+9*c;y+=8
        if walking:tx+=6;ty+=6
        if walk_length:
            tx=97+3.6*sin(a-.7);ty=26+2.5*cos(a-.7)
            y-=h*.42
        if row==11:tx=91+8*s;ty+=16
        if row==12:tx=84+11*sin(2*a);face=.6
        if row==14:x+=4;y+=7;bx+=2;by+=3;ty+=19
        curve=path(bx+13,by+1,91+reach*2,by-6,tx+9*(1-running),ty+20,tx,ty)
        if rag:tail(bx+13,by+1,91+reach*2,by-6,tx+9*(1-running),ty+20,min(tx,114),ty)
        else:stroke(fur,(5.8,1.85),bx+13,by+1,91+reach*2,by-6,tx+9*(1-running),ty+20,tx,ty)
        if orange:
            for j in (5,9,13):
                u,v=curve[j];u1,v1=curve[j+1]
                stroke(stripe,5.8-j*.25,u,v,u,v,u1,v1,u1,v1)
        feet=103
        for j in [-1,1]:
            shift=step*j*(16 if running else 10)
            lift=max(0,j*c)*(10 if walking else 15) if walking or running else 0
            ext=(abs(s)*7 if running else 0)
            X=bx+5+j*8-shift+ext
            Y=feet-5+j*1.8-lift+min(0,h)-5*running
            if walk_length:
                dx,up=walk_foot(t,j,True,walk_length)
                X=bx+5+j*8+dx;Y=feet-5+j*1.8-.87*up
            arm(bx+7+j*6,by+3,X,Y,dim if j<0 else fur,4)
        oval(bx-2,by,23+running*5,16,fur)
        fill(fur,41,60+22*reach+h,54,64+19*reach+h,63,by-16,73,by-16,94,by-13,89,by+13,77,by+14,55,by+15+10*reach,36,by+17+13*reach,41,60+22*reach+h)
        stripes(bx-3,by-14)
        if rag:oval(bx-3,by+5,19,11,"#eef1f5" if ginger==3 else "#eee0d1")
        for j in [-1,1]:
            X=50+j*7+step*j*(18 if running else 11)-(8*abs(s) if running else 0)
            Y=feet+j*2-max(0,-j*c)*(12*walking+14*running)+min(0,h)-6*running
            if walk_length:
                dx,up=walk_foot(t,j,False,walk_length)
                X=50+j*7+dx;Y=feet+j*2-up
            if row==13:
                X-=19+3*c;Y-=1;eye=0 if 4<i<10 else 1
            if row in (8,9,10) and (row==10 or (row==8 and j>0) or (row==9 and j<0)):
                X,Y=[(52+j*16,88),(49+j*28,66),(49+j*35,54),(47+j*32,63),(34+j*12,94),(25+j*6,106),(28+j*6,105),(31+j*6,104),(35+j*7,103),(40+j*7,100),(46+j*7,103),(50+j*7,103)][i]
                if j>0 and i<=4 and not rag:
                    arm(56,by+1+14*reach,X,Y,accent,0,7.9)
            if row==12:Y-=max(0,6*sin(2*a+j*2))
            arm(51+j*5,by+1+14*reach,X,Y,dim if j<0 else fur,-2 if j<0 else 1,6.5)
        if rag:bib(x+6,y,reach)
        tilt=4+step*2 if walk_length else 4+s*2-6*reach+step*3
        facepic(x,y,tilt,eye,face,.9 if row==14 and 2<=i<=8 else 0)
        if row==11:
            if rag:cat=cat.rotate([0,17,47,95][i],Image.Resampling.BICUBIC,center=pt(64,66),translate=pt([0,7,10,2][i],-3))
            else:cat=spin(cat,[0,17,47,95][i],64,66)
        if row==12 and i in (4,5,6,7,8):cat=ImageOps.mirror(cat)
    if rag:outline()
    # An offset contact shadow, followed by a continuous outer keyline.
    scene=blank();d=ImageDraw.Draw(scene)
    jump=up if row==18 else 0
    oval(68,106 if row!=11 else 103,32-10*jump,5,(20,15,20,round(49-28*jump)))
    oval(85,101,24-9*jump,4,(20,15,20,round(24-16*jump)))
    scene=scene.filter(ImageFilter.GaussianBlur(3*S))
    mask=cat.getchannel('A')
    halo=Image.new('RGBA',cat.size,'#fffefa')
    halo.putalpha(mask.resize((N,N)).filter(ImageFilter.MaxFilter(5)).resize(cat.size))
    scene.alpha_composite(halo);scene.alpha_composite(cat)
    if face_right:scene=ImageOps.mirror(scene)
    d=ImageDraw.Draw(scene)
    if row==4:
        for j in range(8):
            z=j*tau/8
            if rag:oval(44+6*cos(z),y-14+5*sin(z),2.45,2.45,'#392f38')
            oval(44+6*cos(z),y-14+5*sin(z),1.52,1.52,(150+((j-i)%8)*15,)*3+(255,))
    if row==6:
        for j in range(3):
            z=(t+j/3)%1
            typeat(59-14*z if face_right else 69+14*z,70-z*29,'Z',9+6*z,(57,54,62,int(255*sin(pi*z)**.5)),border=.8)
    if row in (8,9,10) and 5<=i<=8:
        for j in range(5):
            z=2.2+j*.53;u=10+2*(i-5)
            stroke('#8e6c39',1,23+u*cos(z),105+u*sin(z),23+u*cos(z),105+u*sin(z),23+(u+4)*cos(z),105+(u+4)*sin(z),23+(u+4)*cos(z),105+(u+4)*sin(z))
    if row==11 and 6<=i<=10:
        for j in range(4):
            u=37+16*cos(j*1.57+a);v=48+6*sin(j*1.57+a)
            typeat(u,v,'✦',12,'#f6ba2c','seguisym.ttf',.6)
    if row==12:
        for j in range(2):
            u=(t+j*.5)%1
            typeat(72+17*sin(4*u),49-34*u,'♥',12+u*5,'#ffc344','seguisym.ttf',.65)
        for j in (-1,1):
            X=63+j*(45+2*sin(2*a))
            stroke('#a6a2a2',.78,X,64,X+3*j,72,X+3*j,78,X,85)
    if row==14 and 1<=i<=9:
        bx=90 if face_right else 38
        oval(bx,16,31,11,'#1a1820');oval(bx,16,29,9,'white')
        typeat(bx,15,'MEOW!',12,'#1a1820');oval(83 if face_right else 45,30,2.3,1.8,'white')
    return scene.resize((N,N),Image.Resampling.LANCZOS)
if __name__=='__main__':
    for g in range(2):
        sheet=Image.new('RGBA',(N*12,N*16))
        for r in range(16):
            for i in range(12):
                sheet.paste(pose(r,i,g),(N*i,N*r))
        sheet.save(work/('ginger.png' if g else 'ink.png'))
        sheet.thumbnail((960,1280))
        check=Image.new('RGB',sheet.size,'#ecebeb')
        check.paste(sheet,mask=sheet.getchannel('A'))
        check.save(work/('orange_test.png' if g else 'review.png'))
