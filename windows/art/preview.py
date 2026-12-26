"""Package the standalone interactive playground and create a looping animation sampler from the same runtime frames."""
from mimo_version import VERSION
from pointers import *
import base64
from pathlib import Path
html=(Path(__file__).resolve().parents[1]/'web'/'play.html').read_text(encoding='utf-8')
import json
def embed(p):return base64.b64encode(p.read_bytes()).decode()
html=html.replace('@VERSION@',VERSION)
html=html.replace('@PLUSH@',embed(work/'plush.png')).replace('@TUG@',embed(work/'tug.png'))
html=html.replace('@TURN@',embed(work/'turn.png')).replace('@FETCHGALLERY@',embed(out/'预览'/'Mimo-Fetch.gif'))
html=html.replace('@BONE@',embed(work/'fetch5-0.png')).replace('@TOYTIP@',embed(work/'fetch0-0.png'))
html=html.replace('/*FETCH_FRAMES*/[]',json.dumps([[embed(work/f'fetch{r}-{k}.png') for k in range(24)] for r in [0,14,2,3]]))
html=html.replace('@POUNCE@',embed(work/'pounce.png')).replace('@FACING@',embed(work/'facing.png')).replace('@WAND@',embed(work/'live0-0.png')).replace('@TEXT@',embed(work/'live5-0.png')).replace('@GALLERY@',embed(out/'预览'/'Mimo-Live.gif'))
html=html.replace('/*LIVE_FRAMES*/[]',json.dumps([[embed(work/f'live{r}-{k}.png') for k in range(24)] for r in [0,14,2,3]]))
html=html.replace('@PAW0@',embed(work/'paw-black.png')).replace('@PAW1@',embed(work/'paw-orange.png')).replace('@PAW2@',embed(work/'paw-ragdoll.png')).replace('@PAW3@',embed(work/'paw-silver.png'))
html=html.replace('@PAW4@',embed(work/'paw-schnauzer.png'))
for t,path in [('DOG','schnauzer.png'),('INK','ink-smooth.png'),('GINGER','ginger-smooth.png'),('RAG','ragdoll-rest.png'),('SILVER','silver.png')]:
    html=html.replace('@'+t+'@',base64.b64encode((work/path).read_bytes()).decode())
(work/'play.js').write_text(html.split('<script>')[1].split('</script>')[0],encoding='utf-8')
(out/f'Mimo-Ragdoll-v{VERSION}.html').write_text(html,encoding='utf-8')
assert '<script src=' not in html and '@INK@' not in html
canvas=Image.new('RGB',(840,350),'#efeee9')
d=ImageDraw.Draw(canvas)
d.rounded_rectangle((7,7,832,342),radius=25,fill='#fbfaf7')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
bold=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',16)
names='走路 拍左爪 拍右爪 双爪 伸懒腰 加载 打滚 喵喵叫 呼噜 转圈摔倒 睡觉 橘猫'.split()
rows=[1,8,9,10,13,4,15,14,12,11,6,0]
for i,name in enumerate(names):
    x,y=85+134*(i%6),84+154*(i//6)
    d.text((x,y+56),name,fill='#393531',font=font,anchor='mm')
frames=[]
for k in range(48):
    im=canvas.copy()
    for i,r in enumerate(rows):
        x,y=85+134*(i%6),84+154*(i//6)
        f=(k+i*3)%48
        if r in (8,9,10):f=min(11,(k+[0,2,5,2][i])%24)
        elif r in (15,11,14,12):f=min(11,((k+{15:4,11:16,14:9,12:3}[r])%48)//(1 if r==15 else 2))
        elif r in (1,4):f=f%12
        else:f=f//4
        pic=resize(spr(int(i==11),r,f),108)
        im.paste(pic,(x-54,y-56),pic)
    frames.append(im)
frames[1].save(work/'sample.png')
frames[0].save(out/'预览'/'Mimo.gif',save_all=True,append_images=frames[1:],duration=70,loop=0,disposal=1,optimize=True)
with Image.open(out/'预览'/'Mimo.gif') as gif:assert gif.n_frames==48
