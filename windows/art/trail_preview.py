"""Play the native controller's captured coordinates with the selected companions and their walk and run cycles."""
from mimo_version import VERSION
from draw import out,work
from textpaw import frame
from PIL import Image,ImageOps
import csv
rows=[tuple(int(s) for s in row) for row in csv.reader((work/'trail-path.csv').read_text(encoding='utf-8-sig').splitlines())]
assert len(rows)==160
import json
catalog=json.loads((work/'catalog.json').read_text(encoding='utf8'))
pets=catalog['pets']
cats=[Image.open(work/catalog['files'][f'body-{i}.png']) for i in range(len(pets))]
colors=[f"#{pet['paper']:06x}" for pet in pets]
balls=[Image.open(work/f'fetch0-{i}.png').convert('RGBA') for i in range(24)]
wands=[Image.open(work/f'live0-{i}.png').convert('RGBA') for i in range(24)]
steps=Image.open(work/'facing-selected.png')
frames=[]
strip=Image.new('RGB',(536,312))
for i in range(160):
    page=Image.new('RGB',(536,104*len(pets)))
    # Replay the recorded return trip in both directions for a continuous loop.
    x,y,cx,cy,flip,gait,phase,row=rows[80+i%80]
    if i<80:
        x,cx,flip=520-x,520-cx-68,1-flip
    if i%80==39:assert abs(cx+34-x)>=135
    if i%80==59:assert abs(cx+34-x)==52
    index=192+(gait-1)*48+phase if gait else (i//8)%12
    for g,color in enumerate(colors):
        tile=Image.new('RGB',(536,104),color)
        img=frame(steps,(len(pets)*2+g*12+row-50)*12+phase%12) if gait and row>=50 else frame(cats[g],index)
        f=img.resize((68,68),Image.Resampling.LANCZOS)
        if flip:f=ImageOps.mirror(f)
        wand=(balls if pets[g]['plush'] else wands)[i//2%24]
        tile.paste(f,(cx,cy),f)
        tile.paste(wand,(x-5,y-5),wand)
        page.paste(tile,(0,104*g))
        if g==min(2,len(pets)-1) and i in (39,51,59):
            strip.paste(tile,(0,104*(39,51,59).index(i)))
    frames.append(page)
strip.save(work/'chase-review.png')
frames[0].save(out/'预览'/f'Mimo-Chase-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=[20,30]*80,loop=0,disposal=1)
print(f'160 samples x {len(pets)} skins, verified stop distances.')

# Use the actual native coordinates and the same 60 rendered frames per skin.
leaps=Image.open(work/'pounce-selected.png')
moves=[tuple(map(int,r)) for r in csv.reader((work/'pounce-path.csv').read_text(encoding='utf-8-sig').splitlines())]
assert [r[6] for r in moves if r[6]>=0]==list(range(60))
assert moves[0][:3]==moves[-1][:3]
frames=[]
for t in range(0,3200,20):
    x,cx,cy,gait,phase,row,hunt,flip=moves[(t+8)//16]
    page=Image.new('RGB',(536,124*len(pets)))
    for g,color in enumerate(colors):
        tile=Image.new('RGB',(536,124),color)
        if hunt>=0:sprite=frame(leaps,g*60+hunt)
        elif gait and row>=50:sprite=frame(steps,(len(pets)*2+g*12+row-50)*12+phase%12)
        else:sprite=frame(cats[g],row*12+phase%12 if gait else 0)
        sprite=sprite.resize((84,84),Image.Resampling.LANCZOS)
        if flip:sprite=ImageOps.mirror(sprite)
        tile.paste(sprite,(cx,cy),sprite)
        wand=(balls if pets[g]['plush'] else wands)[t//50%24]
        tile.paste(wand,(x-5,57),wand)
        page.paste(tile,(0,124*g))
    frames.append(page)
frames[54].save(work/'mid-pounce.png')
frames[0].save(out/'预览'/f'Mimo-Pounce-v{VERSION}.gif',save_all=True,append_images=frames[1:],duration=20,loop=0,disposal=1)

# Replay the native reactions to one close encounter with the cursor.
def pointer_reaction(csv_path, name):
    motion=[tuple(map(int,row)) for row in csv.reader((work/csv_path).read_text().splitlines())]
    assert any(20<=r[4]<24 for r in motion) and motion[-1][1]>motion[0][1]+240
    assert any(62<=r[4]<67 for r in motion)==(name=='CursorPounce')
    frames=[]
    for t,(x,cx,cy,flip,row,col) in enumerate(motion):
        page=Image.new('RGB',(608,128*len(pets)))
        for g,color in enumerate(colors):
            tile=Image.new('RGB',(608,128),color)
            if row>=62:
                sprite=frame(leaps,g*60+(row-62)*12+col)
            elif row>=50:
                sprite=frame(steps,(len(pets)*2+g*12+row-50)*12+col)
            else:
                sprite=frame(cats[g],row*12+col)
            sprite=sprite.resize((84,84),Image.Resampling.LANCZOS)
            if flip:sprite=ImageOps.mirror(sprite)
            tile.paste(sprite,(cx,cy),sprite)
            tool=(balls if pets[g]['plush'] else wands)[t*20//50%24]
            tile.paste(tool,(x-5,59),tool)
            page.paste(tile,(0,128*g))
        frames.append(page)
    frames[84 if name=='CursorPounce' else 51].save(work/f'{name.lower()}-review.png')
    frames[0].save(out/'预览'/f'Mimo-{name}-v{VERSION}.gif',save_all=True,append_images=frames[1:],
                   duration=[20]*(len(frames)-1)+[600],loop=0,disposal=1)


pointer_reaction('escape-path.csv','Escape')
pointer_reaction('chase-cursor.csv','CursorPounce')
