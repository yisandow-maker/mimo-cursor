"""Package the standalone interactive playground and create a looping animation sampler from the same runtime frames."""
from mimo_version import VERSION
from pointers import *
import base64
from pathlib import Path
html=(Path(__file__).resolve().parents[1]/'web'/'play.html').read_text(encoding='utf-8')
import json
def embed(p):return base64.b64encode(p.read_bytes()).decode()
html=html.replace('@VERSION@',VERSION)
from html import escape
catalog=json.loads((work/'catalog.json').read_text(encoding='utf8'))
pets=catalog['pets']
def selected(key):
    return embed(work/catalog['files'][key]) if key in catalog['files'] else ''
def js(value):
    return json.dumps(value,ensure_ascii=False).replace('<','\\u003c')
buttons=''.join('<button'+(' class="on"' if j==catalog['default'] else '')+'><img src="data:image/png;base64,'+embed(base/'pets'/p['id']/'icons/tray.png')+'" alt="">'+escape(p['name'])+'</button>' for j,p in enumerate(pets))
avatar=embed(base/'pets'/pets[catalog['default']]['id']/'icons/tray.png')
html=html.replace('@AVATAR@',avatar).replace('@BUTTONS@',buttons).replace('@CATALOG@',js(pets)).replace('@DEFAULT@',str(catalog['default']))
def help_for(p):
    idle='、'.join('「'+escape(p['labels'][i])+'」' for i in p['idle'])
    manual='、'.join('「'+escape(p['labels'][i])+'」' for i in p['manual'])
    hints=[]
    if p['chase']: hints.append('向上或向下滚动滚轮，看看它往哪边追尾巴。')
    if p['tug']: hints.append('按住左键拖动公仔，松手后它就松口。')
    if idle: hints.append('静止满 30 秒后，可能看到'+idle+'。')
    if manual: hints.append(manual+'只在手动点播时出现。')
    return ('<h2>'+escape(p['name'])+'的小把戏</h2><p>'+''.join(hints)+'</p>') if hints else ''
schemes=['Mimo - '+('Ragdoll 2' if p['theme']=='Ragdoll' else p['theme']) for p in pets]
html=html.replace('@PETHELP@',''.join(map(help_for,pets))).replace('@SCHEMES@','、'.join(['Mimo - Plush（公仔）','Mimo - Wand']+schemes))
for group in ('body','paw','extra','turn','tug','slide'):
    html=html.replace('@'+group.upper()+'@',js([selected(f'{group}-{j}.png') for j in range(len(pets))]))
html=html.replace('@PLUSH@',embed(work/'plush.png'))
html=html.replace('@FETCHGALLERY@',embed(out/'预览'/'Mimo-Fetch.gif'))
html=html.replace('@BONE@',embed(work/'fetch5-0.png')).replace('@TOYTIP@',embed(work/'fetch0-0.png'))
html=html.replace('/*FETCH_FRAMES*/[]',json.dumps([[embed(work/f'fetch{r}-{k}.png') for k in range(24)] for r in [0,14,2,3]]))
html=html.replace('@POUNCE@',selected('pounce.png')).replace('@FACING@',selected('facing.png')).replace('@WAND@',embed(work/'live0-0.png')).replace('@TEXT@',embed(work/'live5-0.png')).replace('@GALLERY@',embed(out/'预览'/'Mimo-Live.gif'))
html=html.replace('/*LIVE_FRAMES*/[]',json.dumps([[embed(work/f'live{r}-{k}.png') for k in range(24)] for r in [0,14,2,3]]))
(work/'play.js').write_text(html.split('<script>')[1].split('</script>')[0],encoding='utf-8')
(out/f'Mimo-Ragdoll-v{VERSION}.html').write_text(html,encoding='utf-8')
assert '<script src=' not in html and '@AVATAR@' not in html
canvas=Image.new('RGB',(840,350),'#efeee9')
d=ImageDraw.Draw(canvas)
d.rounded_rectangle((7,7,832,342),radius=25,fill='#fbfaf7')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
bold=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',16)
sheets=[Image.open(work/catalog['files'][f'body-{i}.png']) for i in range(min(2,len(pets)))]
rows=[1,8,9,10,13,4,15,14,12,11,6,0]
names=[pets[0]['labels'][r] for r in rows[:-1]]+[pets[len(sheets)-1]['name']]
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
        pic=resize(sheets[-1 if i==11 else 0].crop((128*f,128*r,128*(f+1),128*(r+1))),108)
        im.paste(pic,(x-54,y-56),pic)
    frames.append(im)
frames[1].save(work/'sample.png')
frames[0].save(out/'预览'/'Mimo.gif',save_all=True,append_images=frames[1:],duration=70,loop=0,disposal=1,optimize=True)
with Image.open(out/'预览'/'Mimo.gif') as gif:assert gif.n_frames==48
