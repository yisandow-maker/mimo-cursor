"""Build fresh projects after copying/removing folders. Run on Windows with Python, Pillow and Node."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def run(folder, *args):
    subprocess.run([sys.executable, '-X', 'utf8', *args], cwd=folder, check=True)


def check(tmp, scenario):
    project = tmp / scenario
    for folder in ['species', 'breeds', 'pets', 'core', 'windows', 'mac']:
        shutil.copytree(ROOT / folder, project / folder, ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copyfile(ROOT / 'build.py', project / 'build.py')
    pets = project / 'pets'
    if scenario == 'without-qiuqiu':
        (pets / 'qiuqiu').rename(tmp / 'qiuqiu')
    elif scenario == 'without-default':
        (pets / 'ginger').rename(tmp / 'ginger')
    elif scenario == 'without-dog':
        (pets / 'schnauzer').rename(tmp / 'schnauzer')
    elif scenario == 'add-dog':
        # Prepare a self-contained second dog with a visibly different tug sequence.
        source = tmp / 'second'
        shutil.copytree(pets / 'schnauzer', source)
        from PIL import Image, ImageOps
        with Image.open(source / 'sprites/slide.png') as original:
            changed = ImageOps.mirror(original)
        changed.save(source / 'sprites/slide.png')
        shutil.copytree(source, pets / 'second')
    elif scenario == 'one':
        for folder in pets.glob('*/pet.py'):
            if folder.parent.name != 'ginger':
                folder.parent.rename(tmp / ('outside-' + folder.parent.name))
    else:
        raise ValueError(scenario)
    expected = {path.parent.name for path in pets.glob('*/pet.py')}
    assert not (project / 'work').exists() and not (project / 'result').exists()
    print('Clean build:', scenario, sorted(expected), flush=True)
    run(project, 'build.py', '--test')
    work = project / 'work/windows'
    run(project, '-m', 'core.generate', 'mac')
    resources = project / 'work/mac/Resources'
    data = json.loads((work / 'catalog.json').read_text(encoding='utf8'))
    roster = data['pets']
    assert {p['id'] for p in roster} == expected
    assert {p.parent.name for p in (resources/'Starter').glob('*/pet.json')} == expected
    with zipfile.ZipFile(work / 'catalog.zip') as z:
        assert len(z.namelist()) == len(roster)*17
        for i,p in enumerate(roster):
            src = pets / p['id']
            assert (work / f'tray-{i}.ico').read_bytes() == (src / 'icons/tray.ico').read_bytes()
            for path in (src / 'cursors').iterdir():
                if path.suffix != '.bin':
                    assert z.read(p['theme']+'/'+path.name) == path.read_bytes()
            if p['tug']:
                raw = (src / 'sprites/slide.png').read_bytes()
                assert raw == (work / f'slide-{i}.png').read_bytes()
                assert raw == (resources/'Starter'/p['id']/'sprites/slide.png').read_bytes()
    if scenario == 'add-dog':
        assert (resources/'Starter/second/sprites/slide.png').read_bytes() != (resources/'Starter/schnauzer/sprites/slide.png').read_bytes()
    if scenario == 'without-dog':
        assert not list(resources.rglob('slide.png'))
        assert not any(k.startswith('slide-') for k in data['files'])
    if scenario == 'without-qiuqiu':
        assert not (resources/'Starter/qiuqiu').exists()
    html, = (project / 'result').glob('*.html')
    page = html.read_text(encoding='utf8')
    for pet in roster:
        assert (pet['name']+'</button>') in page
    assert '@PETHELP@' not in page
    print('PASS:', scenario, flush=True)


if __name__ == '__main__':
    available = {p.parent.name for p in (ROOT/'pets').glob('*/pet.py')}
    cases = {'without-dog':'schnauzer', 'add-dog':'schnauzer', 'without-default':'ginger',
             'without-qiuqiu':'qiuqiu', 'one':'ginger'}
    for scenario in sys.argv[1:] or [k for k,v in cases.items() if v in available and
                                   (k=='one' or (k=='add-dog' and len(available)<10) or
                                    (k.startswith('without-') and len(available)>1))]:
        with tempfile.TemporaryDirectory() as temp:
            check(Path(temp), scenario)
