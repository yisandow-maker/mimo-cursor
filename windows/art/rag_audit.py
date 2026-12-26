"""Check every Ragdoll frame and render a reduced pose strip for inspection."""
from draw import work,base
from textpaw import frame
from PIL import Image
a=Image.open(work/'ragdoll-rest.png')
b=Image.open(work/'paw-ragdoll.png')
im=Image.new('RGB',(12*82,5*82),'#eaece9')
for j,r in enumerate([0,11,15,24,8]):
    for i in range(12):
        f=frame(a,12*r+i).resize((82,82),Image.Resampling.LANCZOS)
        im.paste(f,(82*i,j*82),f)
im.save(work/'rag-grid.png')
bad=[]
for sheet,ct in [(a,360),(b,240)]:
    for i in range(ct):
        x,y,X,Y=frame(sheet,i).getchannel('A').point(lambda a:255 if a>=120 else 0).getbbox()
        if min(x,y,128-X,128-Y)<1:bad.append(i)
assert not bad,bad
print('All 600 poses have transparent margins.')
