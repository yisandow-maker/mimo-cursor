"""One jointed cream rabbit for the pointer, draggable toy and Schnauzer poses."""
from PIL import Image,ImageDraw

def bunny(size,angle=0,flop=0,small=False,bitten=False):
    # Rotate about the blue scarf. Ears and feet lag behind the bite.
    k=6
    im=Image.new('RGBA',(80*k,80*k))
    d=ImageDraw.Draw(im)
    ink='#32283a' if small else '#805952'
    cream='#ffefd2'
    shade='#efcda8'
    pink='#f5968d'
    blue='#406aca'
    w=3.1 if small else 1.5
    def point(x,y):return (round(k*(40+x)),round(k*(40+y)))
    def ellipse(x,y,a,b,c,edge=False):
        d.ellipse((point(x-a,y-b),point(x+a,y+b)),fill=c,outline=ink if edge else None,width=round(w*k))
    def limb(x,y,u,v,r,c):
        for radius,col in ((r,ink),(r-w,c)):
            d.line((point(x,y),point(u,v)),fill=col,width=round(2*k*radius))
            for a,b in ((x,y),(u,v)):ellipse(a,b,radius,radius,col)
    for j in [-1,1]:
        limb(5*j,12,8*j-3*flop,19+j*flop*2,5.5,shade)
        limb(6*j,5,12*j-flop*2,8+j*flop*3,4.7,cream)
    ellipse(0,9,10,11,cream,True)
    ellipse(0,11,5,5,'#fffaf2')
    for j in [-1,1]:
        x=9*j+4*flop
        y=-31+2*j*flop
        if bitten:
            # Tension squeezes both ears together at the jaw. The feet can still swing.
            x,y=2.7*j,-35
        limb(j*5,-19,x,y,5.4,cream)
        if not small:
            d.line((point(j*5,-19),point(x,y)),fill=pink,width=3*k)
            ellipse(x,y,1.5,1.5,pink)
    ellipse(0,-11,14.5,12.5,cream,True)
    for j in [-1,1]:
        ellipse(j*5.6,-11,2 if small else 1.55,2.2,ink)
        if not small:ellipse(j*8.5,-7.5,2.1,1.45,pink)
    ellipse(0,-8,1.8,1.45,ink)
    if not small:
        d.line([point(-3,-5.8),point(-1.2,-5),point(0,-6.7),point(1.2,-5),point(3,-5.8)],fill=ink,width=k)
    limb(-6,1,6,1,4.4 if small else 3.4,blue)
    ellipse(6,3,4,4,'#568af1')
    ellipse(6,3,1.5,1.5,'#e3f7ff')
    im=im.rotate(angle,Image.Resampling.BICUBIC)
    return im.resize((size,size),Image.Resampling.LANCZOS)
