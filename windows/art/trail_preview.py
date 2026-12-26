"""Play the native controller's captured coordinates with the same five skins and their walk and run cycles."""
from mimo_version import VERSION
from draw import out,work
from textpaw import frame
from PIL import Image,ImageOps
import csv
rows=[tuple(int(s) for s in row) for row in csv.reader((work/'trail-path.csv').read_text(encoding='utf-8-sig').splitlines())]
assert len(rows)==160
cats=[Image.open(work/(k+'.png')) for k in ('ink-smooth','ginger-smooth','ragdoll-rest','silver','schnauzer')]
balls=[Image.open(work/f'fetch0-{i}.png').convert('RGBA') for i in range(24)]
wands=[Image.open(work/f'live0-{i}.png').convert('RGBA') for i in range(24)]
steps=Image.open(work/'facing.png')
frames=[]
strip=Image.new('RGB',(536,312))
for i in range(160):
    page=Image.new('RGB',(536,520))
    # Replay the recorded return trip in both directions for a continuous loop.
    x,y,cx,cy,flip,gait,phase,row=rows[80+i%80]
    if i<80:
        x,cx,flip=520-x,520-cx-68,1-flip
    if i%80==39:assert abs(cx+34-x)>=135
    if i%80==59:assert abs(cx+34-x)==52
    index=192+(gait-1)*48+phase if gait else (i//8)%12
    for g,color in enumerate(('#f1ede6','#e6eef3','#dce7df','#ede7f8','#f8e5de')):
        tile=Image.new('RGB',(536,104),color)
        img=frame(steps,(10+g*12+row-50)*12+phase%12) if gait and row>=50 else frame(cats[g],index)
        f=img.resize((68,68),Image.Resampling.LANCZOS)
        if flip:f=ImageOps.mirror(f)
        wand=(balls if g==4 else wands)[i//2%24]
        tile.paste(f,(cx,cy),f)
        tile.paste(wand,(x-5,y-5),wand)
        page.paste(tile,(0,104*g))
        if g==2 and i in (39,51,59):
            strip.paste(tile,(0,104*(39,51,59).index(i)))
    frames.append(page)
strip.save(work/'chase-review.png')
frames[0].save(out/'预览'/f'Mimo-Chase-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=[20,30]*80,loop=0,disposal=1)
print('160 samples x 5 skins, verified stop distances.')

# Use the actual native coordinates and the same 60 rendered frames per skin.
leaps=Image.open(work/'pounce.png')
moves=[tuple(map(int,r)) for r in csv.reader((work/'pounce-path.csv').read_text(encoding='utf-8-sig').splitlines())]
assert [r[6] for r in moves if r[6]>=0]==list(range(60))
assert moves[0][:3]==moves[-1][:3]
frames=[]
for t in range(0,3200,20):
    x,cx,cy,gait,phase,row,hunt,flip=moves[(t+8)//16]
    page=Image.new('RGB',(536,620))
    for g,color in enumerate(('#f1ede6','#e6eef3','#dce7df','#ede7f8','#f8e5de')):
        tile=Image.new('RGB',(536,124),color)
        if hunt>=0:sprite=frame(leaps,g*60+hunt)
        elif gait and row>=50:sprite=frame(steps,(10+g*12+row-50)*12+phase%12)
        else:sprite=frame(cats[g],row*12+phase%12 if gait else 0)
        sprite=sprite.resize((84,84),Image.Resampling.LANCZOS)
        if flip:sprite=ImageOps.mirror(sprite)
        tile.paste(sprite,(cx,cy),sprite)
        wand=(balls if g==4 else wands)[t//50%24]
        tile.paste(wand,(x-5,57),wand)
        page.paste(tile,(0,124*g))
    frames.append(page)
frames[54].save(work/'mid-pounce.png')
frames[0].save(out/'预览'/f'Mimo-Pounce-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=20,loop=0,disposal=1)
