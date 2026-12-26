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
    args = parser.parse_args()
    if sys.platform != 'win32':
        parser.error('Windows required. On a Mac, use zsh mac/Build.command.')
    for stage in ('draw', 'pointers', 'ears', 'wand', 'teaser', 'suite', 'textpaw',
                  'ragdoll', 'loaf', 'silver_build', 'schnauzer_build', 'facing', 'rag_audit', 'paw_audit', 'preview'):
        run('art/' + stage + '.py')
    run('compile.py')
    if args.test:
        run('check.py')
        run('art/trail_preview.py')
        subprocess.run(['node', str(WIN / 'web' / 'logic-test.js')], cwd=ROOT, check=True)
    print('Built:', ROOT / 'result')


if __name__ == '__main__':
    main()
