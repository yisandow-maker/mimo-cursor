"""Locate stable ear or upper contour positions for both cat colors. Share identical anchors with the HTML playground."""
from pointers import *
def anchor(r,f,g=0):
    b=spr(g,r,f)
    # Use the left ear. When the cat turns, use its reflected ear.
    rev=g!=4 and r==12 and 4<=f<=8
    if rev:b=b.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    left=8 if g==2 else 14
    right=46
    top=30 if r==14 else 5
    if r in [11,15]:
        # Stabilize the rolling body instead of following the ear around an arc.
        x,y=(44,58) if r==15 else ((26,27) if f<2 else (38,60))
        return x,y
    if g>=3:
        x,y=ear(b,4,top)
        return (127-x if rev else x),y
    for y in range(top,90):
        xs=[]
        for x in range(left,right):
            R,G,B,A=b.getpixel((x,y))
            if A>=170 and max(R,G,B)<(115 if g==2 else 68):xs.append(x)
        if xs:
            x=round(sum(xs)/len(xs))
            return (127-x if rev else x),y
    raise ValueError((r,f))
if __name__=='__main__':
    data=bytes(v for r in range(16) for i in range(12) for v in anchor(r,i))
    (work/'ears.bin').write_bytes(data)
    for r in range(16):print(r,[anchor(r,i) for i in range(12)])
    check=Image.new('RGB',(12*76,16*76),'#eeeeee')
    for r in range(16):
        for i in range(12):
            x,y=anchor(r,i)
            pic=resize(spr(0,r,i),76)
            d=ImageDraw.Draw(pic)
            X,Y=int((x+.5)*76/128),int((y+.5)*76/128)
            d.ellipse((X-2,Y-2,X+2,Y+2),'#ff514f')
            check.paste(pic,(i*76,r*76),pic)
    check.save(work/'anchors.png')
