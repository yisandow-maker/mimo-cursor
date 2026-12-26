"""Play the native controller's captured coordinates with the same three skins and their walk and run cycles."""
from draw import out,work
from textpaw import frame
from PIL import Image,ImageOps
import csv
rows=[tuple(int(s) for s in row) for row in csv.reader((work/'trail-path.csv').read_text(encoding='utf-8-sig').splitlines())]
assert len(rows)==160
cats=[Image.open(work/(k+'.png')) for k in ('ink-smooth','ginger-smooth','ragdoll-rest')]
wands=[Image.open(work/f'live0-{i}.png').convert('RGBA') for i in range(24)]
steps=Image.open(work/'facing.png')
frames=[]
strip=Image.new('RGB',(536,312))
for i in range(160):
    page=Image.new('RGB',(536,312))
    # Replay the recorded return trip in both directions for a continuous loop.
    x,y,cx,cy,flip,gait,phase,row=rows[80+i%80]
    if i<80:
        x,cx,flip=520-x,520-cx-68,1-flip
    if i%80==39:assert abs(cx+34-x)>=135
    if i%80==59:assert abs(cx+34-x)==52
    index=192+(gait-1)*48+phase if gait else (i//8)%12
    for g,color in enumerate(('#f1ede6','#e6eef3','#dce7df')):
        tile=Image.new('RGB',(536,104),color)
        img=frame(steps,(6+g*12+row-50)*12+phase%12) if gait and row>=50 else frame(cats[g],index)
        f=img.resize((68,68),Image.Resampling.LANCZOS)
        if flip:f=ImageOps.mirror(f)
        wand=wands[i//2%24]
        tile.paste(f,(cx,cy),f)
        tile.paste(wand,(x-5,y-5),wand)
        page.paste(tile,(0,104*g))
        if g==2 and i in (39,51,59):
            strip.paste(tile,(0,104*(39,51,59).index(i)))
    frames.append(page)
strip.save(work/'chase-review.png')
frames[0].save(out/'预览'/'Mimo-Chase-v12.gif',save_all=True,append_images=frames[1:],duration=[20,30]*80,loop=0,disposal=1)
print('160 samples x 3 skins, verified stop distances.')
