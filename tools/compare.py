"""Repeatable native comparison: the same drum loop through every deck, calibration and program."""
import subprocess, wave, os, zipfile
from pathlib import Path
import numpy as np
os.chdir(Path(__file__).resolve().parents[1])
host="../../.sdk-tools/host_sim.exe"
def sample(label,*args,source="drums"):
    path="build/"+label.replace(" ","")+".wav"
    subprocess.run([host,"build/native/reelz.dll","render","--input",source,"--seconds","4","--out",path,*args],check=True,stdout=subprocess.DEVNULL)
    with wave.open(path,"rb") as f:
        return np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").astype(float)/32768
def level(a): return 20*np.log10(np.sqrt(np.mean(a*a))+1e-12), 20*np.log10(np.max(np.abs(a))+1e-12)
clean=sample("clean","--set","Mix=0")
print("input            rms %6.2f  peak %6.2f"%level(clean))
decks=[sample(d+c,"--set","Deck="+d,"--set","Calibration="+c) for d in ["Master","Studio","Cassette"] for c in ["Open","Punch","Thick","Crush"]]
programs=[sample("program%d"%i,"--program",str(i)) for i in range(8)]
for i,a in enumerate(programs): print("program %d        rms %6.2f  peak %6.2f"%((i,)+level(a)))
for group in (decks,programs):
    n=[a/np.sqrt(np.mean(a*a)) for a in group]
    diff=min(np.sqrt(np.mean((a-b)**2)) for i,a in enumerate(n) for b in n[:i])
    print("Minimum RMS difference at equal RMS",diff)
    assert diff>.001
print("silence in: peak %6.2f"%level(sample("hush",source="silence"))[1])
with zipfile.ZipFile("dist/reelz-0.2.0-mpc.zip") as z:
    assert z.testzip() is None
    for name in ["VST/reelz-arm32.so","VST/reelz-arm64.so","plugin.json","version.xml","Plugin Skins/TUI.json"]:
        assert any(f.endswith(name) for f in z.namelist()),z.namelist()
