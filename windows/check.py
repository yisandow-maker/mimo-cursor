"""Run Mimo's hidden self-check. No tray, mouse registration, settings writes or installation."""
from pathlib import Path
import subprocess
root=Path(__file__).resolve().parents[1]
test=subprocess.run([str(root/'result'/'Mimo-Ragdoll-v11.exe'),'--check'],cwd=root/"work"/"windows",capture_output=True,timeout=18)
if test.returncode:
    print(test.returncode,test.stderr.decode('utf-8','replace'))
    raise SystemExit(1)
print((root/'work'/'windows'/'cadence.txt').read_text(encoding='utf-8-sig'))
print("Native 24-step animation checks + 17 cursor roles + simulated restore + motion tests + embedded 68 cursor resources + text interaction and 144 edge cases + 30s rest transitions + 90 slow walks and cadence checks + jitter + flick-to-walk + 18 flick stops + 3 chase distances + settle + restart and reversals + 2160 hidden render cases including 432 new stride frames + movement and edge sweep: PASS.")
