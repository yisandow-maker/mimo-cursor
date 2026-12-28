"""Discover trusted local pet definitions and data-only action clips, independent of directory order."""
from pathlib import Path
import json
import re
import runpy
import struct
from species import Pet

ROOT = Path(__file__).resolve().parents[1]
BASE = '待机 走路 奔跑 坐下 加载 趴下 睡觉 醒来 左爪 右爪 双爪 转圈摔倒 呼噜转身 伸懒腰 喵一声 打滚'.split()
POSES = 'idle walk run sit loading down sleep wake left right both tumble spin stretch voice roll walking running'.split()
ROLES = 'Arrow Help AppStarting Wait Crosshair IBeam NWPen No SizeNS SizeWE SizeNWSE SizeNESW SizeAll UpArrow Hand Pin Person'.split()
CURSORS = [role + ('.ani' if i in (0,2,3,14) else '.cur') for i,role in enumerate(ROLES)]

def layout(pet):
    """Make a virtual atlas. The same order drives native Mac drawing and Windows packing."""
    rows = [(name, 1 if i < 16 else 4) for i,name in enumerate(POSES)]
    if pet['rest']:
        rows.append(('rest', 6))
    if pet['plush']:
        rows.extend([('turn', 4), ('tug', 4)])
    return rows + [('pounce', 5), ('mirrored', 2)]

def validate_art(pet):
    folder = pet['source']
    strips = layout(pet) + [('paw',20), ('strides',12)]
    if pet['tug']:
        strips.append(('slide',3))
    for key,height in strips:
        png(folder/'sprites'/(key+'.png'),height)
    for filename in CURSORS:
        path = folder/'cursors'/filename
        with path.open('rb') as stream:
            signature = stream.read(4)
        require(signature == (b'RIFF' if filename.endswith('.ani') else bytes([0,0,2,0])),path)
    require((folder/'cursors/ears.bin').stat().st_size == 384,folder/'cursors/ears.bin')
    for ext in ('ico','png'):
        icon = folder/'icons'/('tray.'+ext)
        require(icon.stat().st_size>0,icon)


def require(ok, source):
    if not ok:
        raise ValueError(f'Invalid Mimo definition or missing asset: {source}')

def png(path, rows):
    with path.open('rb') as handle:
        data = handle.read(24)
    require(data[:8] == b'\x89PNG\r\n\x1a\n' and data[16:] == struct.pack('>II',1536,128*rows),path)
    return path

def load(folder):
    cls = runpy.run_path(str(folder/'pet.py'))['Companion']
    require(issubclass(cls, Pet) and re.fullmatch('[a-z][a-z0-9_-]*',cls.rig), folder)
    require(re.fullmatch('[a-z][a-z0-9_-]*',folder.name) and isinstance(cls.order,int),folder)
    require(isinstance(cls.name,str) and 0<len(cls.name)<=6,folder)
    require(len(cls.idle) in (0,2), folder)
    require(not (cls.chase or cls.tug) or cls.plush,folder)
    require(not cls.plush or len(cls.idle)==2,folder)
    require(cls.species in ('cat','dog'),folder)
    theme = cls.theme if getattr(cls, 'original', None)==folder.name else 'Pet-'+folder.name
    require(re.fullmatch('[a-zA-Z][a-zA-Z0-9_-]*',theme) and theme.lower() not in ('plush','wand'), folder)
    require(type(cls.paw_clearance) is int and 0<cls.paw_clearance<=250,folder)
    require(type(cls.cursor_pounce) is int and 0<=cls.cursor_pounce<=100,folder)
    require(len(cls.roam)==4 and all(type(x) is int for x in cls.roam)
            and 18<=cls.roam[0]<=cls.roam[1]<=3600 and 0<=cls.roam[2]<=100
            and 25<=cls.roam[3]<=400,folder)
    clips = []
    for path in sorted((folder/'actions').glob('*.json')):
        d = json.loads(path.read_text(encoding='utf8'))
        require(re.fullmatch('[a-z][a-z0-9_-]*',path.stem),path)
        require(d['kind'] in ('idle','prank') and type(d['order']) is int,path)
        require(all(type(d[k]) is int and 0<d[k]<=10000 for k in ('loop_ms','cover_ms')),path)
        require(all(isinstance(d[k],str) and d[k] for k in ('name','exit')),path)
        clips.append(dict(d, id=path.stem, image=png(path.with_suffix('.png'),3)))
    clips.sort(key=lambda a:(a['order'],a['id']))
    keys = [x[0] for x in cls.idle]+[a['id'] for a in clips]
    require(len(set(keys))==len(keys) and len(clips)<=8,folder)
    names = BASE.copy()+['','','扭屁股扑击']+[a['name'] for a in clips]
    for j,title in cls.labels.items():
        names[j]=title
    if cls.tug: names[13]='耍赖拔河'
    if cls.chase: names[15]='追尾巴'
    for j,(_,label,_) in enumerate(cls.idle):
        names[16+j]=label
    # Logical IDs are stable strings. Native indices exist only inside one generated build.
    special = list(range(19,len(names)))
    rest = list(range(16,16+len(cls.idle)))
    gallery = special+rest+[18]+list(range(16))
    manual = [i for i,a in zip(special,clips) if a['kind']=='prank']
    idle = rest+[i for i in special if i not in manual]
    pet = dict(id=folder.name,theme=theme,name=cls.name,order=cls.order,rig=cls.rig,source=folder,
                species=cls.species,clearance=cls.paw_clearance,plush=cls.plush,tug=cls.tug,chase=cls.chase,
                orange=cls.orange_tip,paper=cls.paper,floor=cls.floor,roam=cls.roam,cursor_pounce=cls.cursor_pounce,
                labels=names,rest=bool(rest),gallery=gallery,manual=manual,idle=idle,
                clips=clips,exits=['']*16+[v[2] for v in cls.idle]+['']*(3-len(rest))+[a['exit'] for a in clips],
                times=[160]*19+[a['loop_ms'] for a in clips],
                covers=[1350]*18+[603]+[a['cover_ms'] for a in clips])
    if hasattr(cls,'tug_grip_y'):
        y=cls.tug_grip_y
        require(cls.tug and type(y) is int and 1<=y<=127,folder)
        pet['tug_grip_y']=y
    validate_art(pet)
    return pet

def discover(folder=ROOT/'pets', selected=None):
    found={}
    for path in sorted(folder.glob('*/pet.py')):
        p=load(path.parent)
        key=p['id']
        if key in found:
            raise ValueError(f"Duplicate pet ID {key}: {found[key]['source']} and {path.parent}")
        found[key]=p
    roster = (sorted(found.values(),key=lambda p:(p['order'],p['id']))
              if selected is None else [found[key] for key in selected])
    require(0<len(roster)<=10 and len({p['id'] for p in roster})==len(roster),'choose 1–10 distinct companions')
    # Display copies separately, even if the user has not renamed their labels yet.
    names=set()
    for p in sorted(roster,key=lambda p:(p['theme'].startswith('Pet-'),p['order'],p['id'])):
        label=p['name']
        n=2
        while p['name'] in names:
            p['name']=label[:4]+str(n)
            n+=1
        names.add(p['name'])
    used = {'wand','plush'}
    for p in sorted(roster,key=lambda p:(p['order'],p['id'])):
        theme=p['theme']
        if theme.lower() in used:
            theme='Pet-'+p['id']
            while theme.lower() in used:
                theme='Pet-'+theme
        used.add(theme.lower())
        p['theme']=theme
    return roster

def default(pets):
    return next((i for i,p in enumerate(pets) if p['id']=='ginger'),0)
