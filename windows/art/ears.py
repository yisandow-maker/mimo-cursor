"""Locate stable ear or upper contour positions for each pet. Share identical anchors with the HTML playground."""
from pointers import *
def anchor(r,f,g):
    b=spr(g,r,f)
    # Use the left ear. When the cat turns, use its reflected ear.
    rev=g!=4 and r==12 and 4<=f<=8
    if rev:b=b.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    left=8
    right=46
    top=30 if r==14 else 5
    if r in [11,15]:
        # Stabilize the rolling body instead of following the ear around an arc.
        x,y=(44,58) if r==15 else ((26,27) if f<2 else (38,60))
        return x,y
    if g!=2:
        x,y=ear(b,4,top)
        return (127-x if rev else x),y
    for y in range(top,90):
        xs=[]
        for x in range(left,right):
            R,G,B,A=b.getpixel((x,y))
            if A>=170 and max(R,G,B)<115:xs.append(x)
        if xs:
            x=round(sum(xs)/len(xs))
            return (127-x if rev else x),y
    raise ValueError((r,f))
