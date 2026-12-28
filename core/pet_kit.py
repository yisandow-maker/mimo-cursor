"""Build an offline creator kit from the trusted source tree. Validate exported folders as data only."""
import argparse
import base64
import html
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

from .catalog import ROOT, discover
from .packs import export

TOOLS = ROOT/'tools/pet-kit'
GUIDE = ROOT/'docs/pet-pack-v1.md'


def render(pets, dest):
    """Render the guide's headings, pipe tables, paragraphs and inline emphasis without remote assets."""
    def inline(s):
        s = html.escape(s)
        s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
        return re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)

    article, links = [], []
    table = False
    for line in GUIDE.read_text(encoding='utf8').splitlines()+['']:
        if table and not line.startswith('|'):
            article.append('</table>')
            table = False
        if not line or line.startswith('# '):
            continue
        if line.startswith('## '):
            key = 'part'+str(len(links))
            title = inline(line[3:])
            links.append(f'<a href="#{key}">{title}</a>')
            article.append(f'<h2 id="{key}">{title}</h2>')
        elif line.startswith('|'):
            if line.startswith('| ---'):
                continue
            tag = 'td' if table else 'th'
            if not table:
                article.append('<table>')
                table = True
            cells = [f'<{tag}>{inline(x.strip())}</{tag}>' for x in line.strip('|').split('|')]
            article.append('<tr>'+''.join(cells)+'</tr>')
        else:
            article.append('<p>'+inline(line)+'</p>')

    def image(path):
        return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')

    files = {p['id']:p['source'] for p in pets}
    faces = [files[k] for k in ['ginger','qiuqiu','schnauzer'] if k in files] or list(files.values())[:3]
    badges = ''.join(f'<span style="background-image:url({image(p/"sprites/idle.png")})"></span>' for p in faces)
    page = (TOOLS/'template.html').read_text(encoding='utf8')
    script = (TOOLS/'pet-check.js').read_text(encoding='utf8')
    page = page.replace('@AVATAR@',image(pets[0]['source']/'icons/tray.png')).replace('@FACES@',badges)
    page = page.replace('@NAV@',''.join(links)).replace('@RULES@','\n'.join(article))
    page = page.replace('<script src="pet-check.js"></script>','<script>\n'+script+'\n</script>')
    (dest/'宠物包规范与检查.html').write_text(page, encoding='utf8')


def build(target):
    target = Path(target)
    archive = target.with_name(target.name+'.zip')
    if target.exists() or archive.exists():
        raise FileExistsError('请指定新的工具包目录')
    pets = discover()
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp)/'kit'
        examples = stage/'宠物模板'
        export(pets,examples)
        render(pets,stage)
        shutil.copyfile(GUIDE,stage/GUIDE.name)
        subprocess.run(['node',TOOLS/'check.cjs',*sorted(examples.iterdir())],check=True)
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED) as z:
            for path in sorted(stage.rglob('*')):
                if path.is_file():
                    z.write(path, target.name+'/'+path.relative_to(stage).as_posix())
        stage.rename(target)
    print(archive)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', type=Path)
    build(parser.parse_args().target)
