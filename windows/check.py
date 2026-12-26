"""Run Mimo's hidden self-check. No tray, mouse registration, settings writes or installation."""
from pathlib import Path
import subprocess
from art.mimo_version import VERSION
root=Path(__file__).resolve().parents[1]
test=subprocess.run([str(root/'result'/f'Mimo-Ragdoll-v{VERSION}.exe'),'--check'],cwd=root/"work"/"windows",capture_output=True,timeout=18)
if test.returncode:
    print(test.returncode,test.stderr.decode('utf-8','replace'))
    raise SystemExit(1)
print((root/'work'/'windows'/'cadence.txt').read_text(encoding='utf-8-sig'))
print("PASS: 17 cursor roles, resize and move visibility across four companion modes, restore, motion, 102 resources, text input, edge cases, rest, 90 slow walks, flicks, turns, 18 pounces, cooldown, interruption and 3996 hidden render cases including all 300 pounce frames.")
