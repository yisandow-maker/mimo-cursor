"""Original lynx-bicolor rig for Mimo. Coordinates use the same 128px pose space as draw.py."""
import draw as r
from draw import oval,stroke,fill,pt,blank,spin,S
from PIL import Image,ImageDraw,ImageFilter
from math import pi,sin,cos
cream='#fffbf4'
seal='#564340'
def outline():
    # Two-tone rim for light and dark desktops.
    a=r.cat.getchannel('A')
    edge=Image.new('RGBA',a.size,'#66534e')
    edge.putalpha(a.resize((256,256)).filter(ImageFilter.MaxFilter(7)).resize(a.size))
    edge.alpha_composite(r.cat)
    r.cat=edge

def tail(*p):
    points=r.path(*p)
    # Continuous warm gradient and a single, tapered plume. Keep the tip dark.
    for j in range(65):
        u=j/64
        k=min(15,j//4)
        a,b=points[k];c,d=points[k+1]
        x=a+(c-a)*(16*u-k);y=b+(d-b)*(16*u-k)
        h=5.2+3.8*sin(pi*u*.93)+.35*u
        t=u*u*(3-2*u)
        value=13*cos(5*pi*u)*sin(pi*u)
        shade=tuple(int(v+(w-v)*t+value) for v,w in zip((162,132,112),(78,57,54)))
        oval(x,y,h,h,shade)

def torso(x,y,lean):
    # One seated silhouette, a curved haunch, and a single planted front leg.
    fill('#d5c0ad',x-12,y,x+10,y-15,96,75,96,101,96,116,82,116,68,116,42,116,37,104,x-12,y)
    fill('#bea493',95,97,90,115,79,104,68,111,65,115,69,116,78,116,92,115,96,110,95,97)
    fill('#e2cdb9',72,103,71,93,79,89,86,92,79,92,76,96,72,103)
    fill('#eee2d6',76,113,72,116,60,117,56,112,54,107,63,97,66,94,67,103,64,109,76,113)
    X=61-2*lean
    stroke('#c5ad9f',(8.2,8),x+10,y+14,x+14,y+24,X+1,103,X+1,108)
    stroke('#f6eee5',(9,7.4),x+8,y+14,x+11,y+26,X,103,X,108)
    oval(X-.8,109,8,6.9,cream)
    stroke('#dcc9bb',(.7,.25),X-3,114,X-3,113,X-3,112,X-2,112)

def reach_arm(x,y,px,py,u,down):
    # Keep the shoulder under the ruff. The elbow unfurls first, then the wrist.
    ax=x-3;ay=y+17
    q=sin(pi*u)
    outer=px+(.24 if not down else .42)*(ax-px)-2*q
    bend=ay+(py-ay)*.27+u*(2 if down else 1)+3*q
    path=(ax,ay,ax-8*u,ay+1+q*4,outer+1.5+5*u,bend+5*u,outer,bend,
          outer-(1.5+5*u),bend-5*u,px+2*u,py+(-4 if down else 10)*u,px,py)
    stroke('#d6c0b2',(10,7.25),*path)
    stroke(cream,(9.6,6.8),*path)
    oval(px,py,8.25,8.2,cream)
    # Overlap the joint with the breast, opening the outline at the shoulder.
    bib(x+2,y,.12)
    if u<.34:
        stroke('#e2d2c3',(.68,.2),px-2,py+6,px-2,py+5,px-2,py+4,px-1,py+4)
    else:
        s=min(1,(u-.34)/.43)
        oval(px+.3,py+2.4,3.9*s,3.1*s,'#df8790')
        for dx,dy in [(-4.1,-1.6),(-.9,-4.2),(2.9,-3.35)]:
            oval(px+dx,py+dy,1.56*s,1.67*s,'#e99096')

def bib(x,y,k=0):
    a=1-.52*k
    def q(*v):return [x+n if j%2==0 else y+n*a for j,n in enumerate(v)]
    fill('#e3d6cd',*q(-16,1,-23,8,-19,23,-12,29,-10,31,-7,32,-6,31,-5,33,1,34,4,35,19,31,23,18,20,5))
    fill(cream,*q(-17,0,-22,14,-18,22,-13,26,-14,23,-13,22,-13,21,-10,28,-5,30,0,32,-1,30,0,29,0,28,3,31,8,30,13,27,11,26,11,25,11,25,20,23,23,15,21,4))
def head(x,y,angle=0,eye=1,face=0,mouth=0,*,shy=0,gaze=0):
    lay=blank();r.d=ImageDraw.Draw(lay)
    mid=x+3*(1-face)
    ears=True
    def shape(c,*v):
        if ears and shy:
            # Drop the ear tips outwards around the fixed roots.
            v=tuple(n+shy*max(0,-v[i|1]-15)*(.47 if i%2==0 else .94)
                    for i,n in enumerate(v))
        fill(c,*[mid+j*n if i%2==0 else y+n for i,n in enumerate(v)])
    for j in (-1,1):
        shape(seal,8,-19,12,-28,19,-35,25,-36,23,-33,25,-20,21,-10)
        shape('#a18179',10,-19,13,-25,17,-30,22,-32,21,-27,23,-20,19,-14)
        shape('#f0dcd2',11,-15,15,-23,18,-25,21,-26,19,-24,19,-22,18,-21,20,-22,21,-22,23,-22,20,-19,19,-15,18,-12)
    ears=False
    oval(mid,y-4,23,21,'#d9c8b8')
    for j in (-1,1):
        shape('#e1d2c2',14,-18,23,-17,24,-10,28,-5,26,-5,26,-5,25,-5,26,-2,28,0,30,2,26,2,26,2,25,2,26,4,27,5,28,6,18,14,12,16,3,16)
        shape(cream,0,3,12,3,23,8,29,4,27,9,24,10,20,11,21,12,22,12,23,12,20,15,8,19,-1,16)
    x=mid-5.3*(1-face)
    mid=x
    for j in (-1,1):
        shape('#ac9180',2,2,4,-11,17,-17,22,-7,18,-7,18,-7,18,-6,22,-6,24,-3,25,-2,23,-2,22,-2,20,-2,24,0,24,3,24,3,21,7,12,10,4,8)
        shape('#796056',3,5,5,-2,8,-7,21,-8,14,-4,13,1,9,4,5,5,5,5,3,5)
        shape('#83695d',13,5,17,2,22,3,23,4,19,4,18,6,15,7)
        shape('#6c544a',6,-23,10,-25,10,-22,8,-18,6,-14,7,-11,4,-9,5,-13,3,-16,6,-23)
        shape('#91786a',13,-18,13,-13,12,-12,9,-10,10,-14,10,-17,13,-18)
    j=1
    shape('#58423c',-2,-24,-1,-26,2,-26,2.5,-24,3,-18,1,-16,0,-12,-2,-15,-4,-19,-2,-24)
    shape(cream,0,-11,-4,-4,-2,1,-8,5,-19,4,-17,16,0,17,17,16,19,4,8,5,3,2,3,-6,0,-11)
    for j in (-1,1):
        X=x+j*(9.4+.6*face);Y=y+j*(1-face)*.8-1
        w=5.8-(1-face)*(1.15 if j<0 else .25)
        if eye>.23:
            h=5.8*eye
            oval(X,Y+1,w+.8,h+1.3,'#faecde')
            oval(X,Y-.3,w+.65,h+.9,'#342c31')
            oval(X,Y+.28,w-.4,h,'#529ada')
            oval(X,Y+h*.34,w-1.2,h*.68,'#8bd5ff')
            px=X-.58+gaze*1.95
            oval(px,Y-.52+shy*.8,w-2.1-.45*shy,h*.81,'#13243f')
            oval(X-1.8+gaze*1.95,Y-h*.48+shy*.8,1.43,1.38*eye,'white')
            stroke('#352a2a',(1.2,.2),X+j*w,Y-1,X+j*w,Y-1,X+j*(w+1),Y-1,X+j*(w+2),Y-3)
        else:
            q=3.6 if eye>=0 else -4
            stroke('#423437',1.42,X-w,Y,X-w*.5,Y+q,X+w*.5,Y+q,X+w,Y)
        if shy:
            oval(X+3*j,Y+7,5*shy,2.25*shy,'#f29e91')
            for p in (-1.6,1.6):
                a=X+3*j+p
                stroke('#d57572',.57,a-.7,Y+7+shy,a,Y+7,a,Y+7,a+.7,Y+7-shy)
        if shy>.4:
            stroke('#704d48',.81,x,y+9,x+j,y+10,x+2*j,y+9,x+3.4*j,y+10)
        elif not mouth:stroke('#825d57',.72,x,y+8,x+1*j,y+11,x+3*j,y+11,x+4*j,y+9)
    if mouth:
        oval(x,y+10,3.9,4.5*mouth,'#672e43');oval(x,y+12,3.2,2.5*mouth,'#f58d91')
    j=1
    shape('#c2636e',-3.4,5.4,-3,4,3,4,3.4,5.4,3,7,1,9,0,9,-1,9,-3,7,-3.4,5.4)
    oval(x-.3,y+5.7,2.25,1.2,'#fa9aa1')
    # A narrow cast shadow follows the moving cheek, clipped to the existing chest.
    face_layer=spin(lay,angle,x,y)
    shade=Image.new('RGBA',r.cat.size,'#8c6353')
    shade.putalpha(face_layer.getchannel('A').point(lambda a:a*0.30))
    shadow=blank()
    shadow.alpha_composite(shade,(0,round(2.2*S)))
    shadow.putalpha(r.ImageChops.multiply(shadow.getchannel('A'),r.cat.getchannel('A')))
    r.cat.alpha_composite(shadow)
    r.cat.alpha_composite(face_layer);r.d=ImageDraw.Draw(r.cat)

def carton(i):
    # Overhead view of the cat curled up in the box, looking up upside down.
    im=blank();r.cat=im;r.d=ImageDraw.Draw(im)
    def poly(col,*points):r.d.polygon([pt(*p) for p in points],fill=col)
    def rect(a,b,c,d,col):r.d.rectangle(pt(a,b)+pt(c,d),fill=col)
    rect(24,26,104,105,'#8c5e41')
    poly('#e3b274',(24,26),(32,12),(96,12),(104,26))
    poly('#deab6f',(24,26),(24,105),(9,95),(9,35))
    poly('#deab6f',(104,26),(104,105),(119,95),(119,35))
    rect(28,29,100,102,'#654332')
    oval(64,71,34,30,'#d2bba6')
    oval(64,64,32,29,cream)
    a=i*pi/6
    head(64,54+2*sin(a),180+9*sin(a),0 if i==8 else 1,1)
    for j in (-1,1):
        oval(64+j*26,39+j*3*sin(a),8,9,'#c8afa2')
        u=64+j*26;v=38+j*3*sin(a)
        oval(u,v,7.4,8,cream)
        oval(u,v+1.6,3.4,2.7,'#e5878d')
        for dx in (-3.5,0,3.5):oval(u+dx,v-(4 if dx==0 else 2.5),1.31,1.46,'#e5878d')
    poly('#edbd83',(24,103),(104,103),(96,116),(32,116))
    rect(57,104,71,116,'#fbda9f')
    outline()
    return r.cat.resize((128,128),Image.Resampling.LANCZOS)
