"""Write portable, data-only pet folders shared by both native applications."""
import json
import shutil
from .catalog import CURSORS, layout


def manifest(p):
    data = {k:p[k] for k in ('id','name','order','theme','paper','floor','clearance','rest',
                              'plush','orange','tug','chase','labels','times','covers','manual')}
    if 'tug_grip_y' in p:
        data['tug_grip_y']=p['tug_grip_y']
    data.update(format=1, actions=[a['id'] for a in p['clips']])
    return json.dumps(data, ensure_ascii=False, indent=2)+'\n'


def assets(p):
    yield 'icons/tray.png'
    yield 'icons/tray.ico'
    yield 'cursors/ears.bin'
    for name in CURSORS:
        yield 'cursors/'+name
    for key,_ in layout(p)+[('paw',20),('strides',12)]+([('slide',3)] if p['tug'] else []):
        yield 'sprites/'+key+'.png'
    for a in p['clips']:
        yield 'actions/'+a['id']+'.png'


def export(pets, target):
    for pet in pets:
        dest = target/pet['id']
        for name in assets(pet):
            (dest/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(pet['source']/name,dest/name)
        (dest/'pet.json').write_text(manifest(pet),encoding='utf8')


if __name__ == '__main__':
    from .catalog import discover
    import sys
    for pet in discover(selected=sys.argv[1:] or None):
        path = pet['source']/'pet.json'
        path.write_text(manifest(pet),encoding='utf8')
        print(path)
