"""Build a stationary-hotspot animated wand, text cursor and paw link cursor for Mimo."""
from pointers import *
from draw import path
from PIL import ImageFilter
from math import pi,sin,cos
K=12; ink='#19151f';gold='#ffc249';warm='#f9755a'
def points(p):return [(round(x*K),round(y*K)) for x,y in p]
def dot(c,x,y,r):d.ellipse(tuple(t*K for t in (x-r,y-r,x+r,y+r)),fill=c)
def line(c,w,*p):
    a=path(*p) if len(p)>4 else (p[:2],p[2:])
    d.line(points(a),fill=c,width=round(K*w),joint='curve')
    for x,y in [a[0],a[-1]]:dot(c,x,y,w/2)
def shape(c,*p):d.polygon(points(path(*p)),fill=c)
def make(role,t):
    global d
    b=Image.new('RGBA',(32*K,32*K));d=ImageDraw.Draw(b)
    if role==0:
        # Tip & grip stay put. The spring bends with a delayed flick at the feather tips.
        a=2*pi*t;u=(1-cos(a))*.5
        x=17.7+1.75*sin(a);y=5+6.3*u
        line(ink,1.5,5.6,5.6,11,7+5*u,12.5+1.7*sin(a),1.5+12*u,x,y)
        line(ink,2.6,5.5,5.5,24,27)
        line(ink,4.9,18.6,20.7,25.2,28)
        line('#dd7450',2.5,18.6,20.7,25.2,28)
        line(gold,2.4,19,21.2,20.1,22.5)
        line(gold,1.6,24.7,27.4,25.2,28)
        def feather(length,w,theta,c):
            def f(*p):
                out=[]
                for i in range(0,len(p),2):
                    dx,dy=p[i]*length,p[i+1]*w
                    out.extend([x+cos(theta)*dx-sin(theta)*dy,y+sin(theta)*dx+cos(theta)*dy])
                return out
            shape(ink,*f(0,0,.15,-.95,.56,-.80,1,0,.6,.49,.22,.71,0,0))
            shape(c,*f(.06,0,.25,-.57,.52,-.59,.87,-.04,.64,.22,.38,.39,.06,0))
            line(ink,.68,*f(.08,0,.19,-.1,.25,-.11,.48,-.11))
        theta=.47*u-.21*sin(a)
        feather(10.7,5.65,theta-.06,'#ffb339')
        feather(13.45,6.3,.74+theta-.13*sin(a-.3),warm)
        dot(ink,x,y,2.4);dot(gold,x,y,1.25)
        dot(ink,5.5,5.5,4);dot(gold,5.5,5.5,2.7);dot('#fff4ce',4.6,4.4,.8)
    elif role==1:
        # Keep the text insertion point clear below a small golden paw.
        line(ink,1.9,16.5,8,16.5,26)
        line(ink,1.9,12.3,25.8,15,25.8,17.5,25.8,20.2,25.8)
        line(ink,1.9,12.3,8,15,8,17.5,8,20.2,8)
        for x,y in [(12.3,4.8),(15,2.6),(18,2.6),(20.7,4.8)]:
            dot(ink,x,y,1.45);dot(gold,x,y,.89)
        dot(ink,16.5,6.5,2.9);dot(warm,16.5,6.5,1.95)
        line(ink,2.1,16.5,26,19,27,21.5,31,24,26.5)
        dot(gold,23.5,27,1.12)
    else:
        # Pointing toe and three smaller toes form a conventional hand silhouette.
        line(ink,5.9,11.5,5,11.5,18.5)
        line(ink,6.0,16.6,11.5,16.6,19.8)
        line(ink,5.7,21.4,13.1,21.4,20.2)
        line(ink,5,25.4,15.8,25.4,20.3)
        line(ink,6,5.8,15.5,10.7,21.7)
        shape(ink,6,19,11,16,24,17,27.9,18,28.1,24,24,24,24,28,19,29,15,29,12,28,12,24,9,23,6,19)
        for x,y in [(11.5,5.3),(16.6,12),(21.4,13.6),(25.5,16.1)]:dot(gold,x,y,1.42 if x<12 else 1.18)
        for x,y in [(13.6,20.6),(19.5,20.6),(16.6,18.6)]:dot('#ff9477',x,y,2.75)
        line(ink,4.7,13,27.8,23,27.8);line(warm,2.1,13,27.8,23,27.8)
        dot(ink,18,28,2.8);dot(gold,18,28,1.75)
        q=1.8+1.15*sin(t*2*pi);x=23;y=5
        d.polygon(points([(x,y-q),(x+.75,y-.75),(x+q,y),(x+.75,y+.75),(x,y+q),(x-.75,y+.75),(x-q,y),(x-.75,y-.75)]),fill='#e69711')
    box=b.getchannel('A').getbbox()
    assert min(box[0],box[1],32*K-box[2],32*K-box[3])>=K*.8,(role,t,box)
    mask=b.getchannel('A').resize((256,256)).filter(ImageFilter.MaxFilter(17))
    outpic=Image.new('RGBA',b.size,'white');outpic.putalpha(mask.resize(b.size));outpic.alpha_composite(b)
    return outpic
if __name__=='__main__':
    files=[]
    layers=[]
    for role,(name,hx,hy,rate) in enumerate([('Wand',20,20,3),('Text',64,64,0),('Link',44,12,4)]):
        pics=[make(role,k/24) for k in range(24 if rate else 1)]
        frames=[cur(im,hx,hy,True) for im in pics]
        if role==0:
            for im in pics[1:]:
                assert resize(im,32).crop((3,3,6,7)).tobytes()==resize(pics[0],32).crop((3,3,6,7)).tobytes()
        file=out/'指针'/(name+('.ani' if rate else '.cur'))
        file.write_bytes(ani(frames,rate) if rate else frames[0])
        files.append((file,hx,hy))
        if role==2:(work/'Link.cur').write_bytes(frames[0])
        for i,p in enumerate(pics):resize(p,32).save(work/(name+str(i)+'.png'))
        layers.append(pics)
    check(files)
    tape=[]
    for i in range(24):
        canvas=Image.new('RGB',(600,174),'#f6f5f3')
        dr=ImageDraw.Draw(canvas)
        for j,label in enumerate(['普通移动','文本选择','链接选择']):
            x=100+200*j
            p=resize(layers[j][i%len(layers[j])],84)
            canvas.paste(p,(x-42,19),p)
            dr.text((x,134),label,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16),anchor='mm',fill=ink)
        tape.append(canvas)
    tape[0].save(out/'预览'/'Preview.gif',save_all=True,append_images=tape[1:],loop=0,duration=50,disposal=1)
    tape[0].save(work/'small.png')
