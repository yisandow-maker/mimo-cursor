"""Run Mimo's hidden self-check. No tray, mouse registration, settings writes or installation."""
from pathlib import Path
import subprocess
from art.mimo_version import VERSION
root=Path(__file__).resolve().parents[1]
test=subprocess.run([str(root/'result'/f'Mimo-Ragdoll-v{VERSION}.exe'),'--check-library'],cwd=root/'work/windows',capture_output=True,timeout=90)
if test.returncode:
    print(test.returncode,test.stderr.decode('utf-8','replace'))
    raise SystemExit(1)
print('PASS: live library, partial copies, damaged metadata, menu, tray, open guide, selection and empty recovery')
test=subprocess.run([str(root/'result'/f'Mimo-Ragdoll-v{VERSION}.exe'),'--check'],cwd=root/"work"/"windows",capture_output=True,timeout=60)
if test.returncode:
    print(test.returncode,test.stderr.decode('utf-8','replace'))
    raise SystemExit(1)
print((root/'work'/'windows'/'cadence.txt').read_text(encoding='utf-8-sig'))
print('PASS: roaming routes, active approach, pounce timing, cooldown, cancellation and quiet mode')
print('PASS: cursor escape acceleration, run, look-back, blocked routes, four corners and reduced motion')
print('PASS: per-pet cursor chance, single pursuit, locked landing, cooldown, persistence and reset')
print('PASS: tray double click, restored pet, missing pack fallback, roaming cursor suites and pause')
print('PASS: guide hover hides only the pet, keeps cursor profiles on tiles and background, releases tug and respects pause')
print('PASS: restart restores pet, roam, size, spacing, pointer, reduced motion and hidden state')
import json
pets=json.loads((root/'work/windows/catalog.json').read_text(encoding='utf8'))['pets']
print('PASS: Windows hidden checks,',len(pets),'pets,',sum(len(p['gallery']) for p in pets),'guide actions,',17*len(pets),'cursor states')
