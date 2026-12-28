"""Regenerate Reelz from the baked Blender plates. No installation."""
from pathlib import Path
import os,sys,subprocess
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sdk=root.parents[1]
exe=".exe" if os.name=="nt" else ""
lib="build/native/reelz."+("dll" if exe else "dylib" if sys.platform=="darwin" else "so")
def run(*args):
    print(*args,flush=True)
    subprocess.run(args,check=True)
def tool(name,*args):run(sys.executable,sdk/"tools"/(name+".py"),root,*args)
run(sys.executable,"tools/panel.py")
tool("build","--target","native")
run(sys.executable,"tools/make_skin.py","build/params.json","skins","--preview","docs/skin-preview")
run(sys.executable,root.parent/"GreasyCratez-Handbook/tools/logo_check.py",root)
tool("build")
run(sdk/".sdk-tools"/("host_sim"+exe),lib,"test","--wav","build/test.wav")
run(sdk/".sdk-tools"/("preset_report_check"+exe),lib)
tool("preview_ui")
tool("package")
