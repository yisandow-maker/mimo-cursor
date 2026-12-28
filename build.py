"""Generate Windows sprites, cursors, the standalone executable and offline playground."""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WIN = ROOT / 'windows'


def run(script):
    print('Building', script, flush=True)
    subprocess.run([sys.executable, '-X', 'utf8', str(WIN / script)], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', help='also run native and Node.js checks')
    parser.add_argument('--pets',nargs='+',help='pet IDs in display order, default auto-discovery')
    parser.add_argument('--reuse-art',action='store_true',help='reuse shared cursor tools only')
    args = parser.parse_args()
    if sys.platform != 'win32':
        parser.error('Windows required. On a Mac, use zsh mac/Build.command.')
    work=ROOT/'work/windows'
    for path in (work,ROOT/'result/指针',ROOT/'result/预览',ROOT/'_control'):
        path.mkdir(parents=True,exist_ok=True)
    # Only the two shared tool sets can be cached. Every pet comes from its own folder.
    if not args.reuse_art or not (work/'shared-tools.ready').exists():
        for stage in ('wand','teaser','suite'):
            run('art/'+stage+'.py')
        (work/'shared-tools.ready').write_text('1')
    subprocess.run([sys.executable, '-m', 'core.generate', 'windows', *(args.pets or [])], cwd=ROOT, check=True)
    run('art/preview.py')
    run('compile.py')
    if args.test:
        run('art/paw_audit.py')
        run('check.py')
        run('art/trail_preview.py')
        subprocess.run(['node', str(WIN / 'web' / 'logic-test.js')], cwd=ROOT, check=True)
    print('Built:', ROOT / 'result')


if __name__ == '__main__':
    main()
