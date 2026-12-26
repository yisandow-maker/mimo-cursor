"""Live dog cursors. All coordinates are in the nominal 32 px Windows grid."""
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from pointers import resize
K=8
ink='#262532'
cream='#fff4df'
orange='#ff7746'

def portrait():
    import schnauzer as dog
    dog.start()
    dog.face(64,64,1,0,False,.69)
    return dog.finish().crop((27,27,101,101))

def render(role,frame,head):
    b=Image.new('RGBA',(32*K,32*K))
    d=ImageDraw.Draw(b)
    a=frame*pi/12
    def dot(x,y,r,c):
        d.ellipse(tuple(round(i*K) for i in (x-r,y-r,x+r,y+r)),fill=c)
    def line(c,w,*xy):
        d.line([(round(x*K),round(y*K)) for x,y in xy],fill=c,width=round(w*K),joint='curve')
        for p in (xy[0],xy[-1]):dot(*p,w/2,c)
    def ball(x,y,r):
        dot(x,y,r,ink)
        dot(x,y,r-1.5,orange)
        def rotate(u,v):
            return x+r*(u*cos(a)-v*sin(a)), y+r*(u*sin(a)+v*cos(a))
        for j in [-1,1]:
            line(cream,1.24,*[rotate(j*(.41+.39*(v/10)**2),v/10) for v in range(-5,6)])
        dot(x-r*.24,y-r*.39,r*.12,'#ffe4a2')
    def pointer():
        d.polygon([(4*K,4*K),(13*K,6*K),(9*K,9*K),(6*K,13*K)],fill=ink)
        dot(5,5,.87,ink)
    def spinner(x,y,r):
        for j in range(12):
            q=a+j*pi/6
            dot(x+cos(q)*r,y+sin(q)*r,r*(.068+.009*j),orange if j>8 else (116+13*j,104+12*j,107+11*j))
    def bone(x,y,w):
        line(ink,4,(x-w,y),(x+w,y))
        for j in [-1,1]:
            for h in [-1,1]:dot(x+j*w,y+h*1.15,2.12,ink)
        line(cream,1.55,(x-w,y),(x+w,y))
        for j in [-1,1]:
            for h in [-1,1]:dot(x+j*w,y+h*1.15,1,cream)
    hot=(20,20)
    if role==0:
        pointer()
        for x,y in ((8.5,20.5),(20.5,8.5)):
            line(ink,1.55,(x,y),(x+4.5,y+4.5))
        ball(17+.85*sin(a),17+1.35*cos(a),8.2)
    elif role==5:
        hot=(64,64)
        line(ink,1.9,(16,6),(16,26))
        bone(16,5.2,4.3)
        line(ink,2,(11,26),(21,26))
        dot(21,26,2.3,ink)
        dot(21,26,1.24,orange)
    elif role==14:
        hot=(44,12)
        # White paw with a coral cuff and a small swinging tag.
        for color,l in ((ink,0),(cream,1.45)):
            for x,y in ((11,5),(16,11),(21,13),(25,16)):
                line(color,6.8-2*l,(x,y),(x,20))
            line(color,7-2*l,(6,16),(13,23))
            line(color,12-2*l,(13,20),(22,20))
        dot(17,19,3.4,'#c4786c')
        for x,y in ((11,5.5),(16,11),(21,13),(25,16)):dot(x,y,1.1,'#c4786c')
        line(ink,5,(12,26),(23,26))
        line(orange,2.45,(12,26),(23,26))
        dot(17+2.5*sin(a),28,2.35,ink)
        dot(17+2.5*sin(a),28,1.3,'#ffc564')
    elif role==3:
        hot=(64,64)
        dot(16,16,14.4,ink)
        spinner(16,16,11.5)
        b.alpha_composite(resize(head,16*K),(8*K,8*K))
    else:
        pointer()
        ball(12,19,6.5)
        x,y=22,10
        dot(x,y,8.1,ink)
        if role==2:spinner(x,y,5.9)
        if role==1:
            d.text((x*K,9*K),'?',font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',14*K),anchor='mm',fill=cream)
        if role==7:
            dot(x,y,6.8,'#ee5246')
            dot(x,y,4.6,cream)
            line('#ee5246',2.4,(18,6),(26,14))
        if role==15:
            d.polygon([(15*K,13*K),(29*K,13*K),(22*K,23*K)],ink)
            dot(x,y,6,orange)
            dot(x,y,2.6,ink)
        if role==16:
            dot(x,7.5,2.7,cream)
            line(cream,4,(19,13),(25,13))
    rim=Image.new('RGBA',b.size,'white')
    rim.putalpha(b.getchannel('A').filter(ImageFilter.MaxFilter(15)))
    rim.alpha_composite(b)
    return rim,hot
