"""Reelz front panel and factory sounds."""
from pathlib import Path
from gz_contract import *
root=Path(__file__).resolve().parents[1]
NAME="Reelz"
page("TAPE")
add("level","Level",0,-24,12,"dB",dec=1,hidden=True)
col("TRANSPORT")
add("wow","Wow",0)
add("flutter","Flutter",0)
add("hiss","Hiss",0)
add("mix","Mix",100)
col("RECORDER")
choice("deck","Deck",["Master","Studio","Cassette","Bypass"],1)
choice("cal","Calibration",["Open","Punch","Thick","Crush"],1)
add("drive","Drive",6,-12,24,"dB",dec=1)
choice("head","Headroom",["Low","Pro","High"],1)
col("PRINT")
add("bias","Bias",0,-100,100)
add("enhance","Enhance",20)
add("width","Width",100,0,200)
ref("level")
ID=finish()
SOUND=len(params)
TABS=[("TAPE",0,0)]
THEME = dict(                                                       # seafoam: vinyl, walnut sides, black piping and knobs, ivory plates
    ground="vinyl", panel=(108, 190, 179), ink=(26, 14, 8), soft=(10, 31, 34), rule=(40, 20, 10), frame=(44, 22, 10),
    tab=(244, 238, 222), tabtext=(34, 20, 12), accent=(250, 244, 228), warm=(255, 236, 206), focus=(255, 255, 255),
    knob=(26, 25, 26), knob_cap=(38, 36, 37), collar=(234, 161, 71), pointer=(250, 246, 234), bezel=(22, 20, 20), bezel_metal=0.0, screw=(206, 208, 212),
    cheek=((70, 38, 20), (112, 66, 36), (150, 94, 54)), cheek_coat=0.35, piping=(18, 17, 18), panel_rough=0.5, panel_coat=0.15, exposure=0.80,
    key_a=(244, 238, 222), key_b=(230, 220, 200), key_pad=(244, 238, 222), key_on=(255, 190, 90), key_ink=(34, 20, 12), key_soft=(170, 150, 130), key_on_ink=(40, 18, 4),
    key_pad_on=(255, 190, 90), pad_ink=(34, 20, 12),
)
SUBTITLE={"TAPE":"stereo tape recorder"}
SHORT={}
SCENES={"TAPE":("TRANSPORT",["Push Drive for thicker tape.","Mix blends in the clean input."])}
NOTES={}
SCENE_PARAM={"TAPE":[("deck","transport.png",3,0,450)]}
PROGRAM_KNOBS=[[params[i][0] for i in col] for _,col in pages["TAPE"]]
TILE_CROP=(58,98,448,548)
if __name__=="__main__":
    write(root,"0.3.0","Gc3p","Stereo tape machine: three decks, four calibrations, wow, flutter and hiss.",SOUND)
    write_bank(root,[
        ("Mixdown",{}),
        ("Master Glue",dict(deck=0,cal=0,drive=4,head=2,bias=40,enhance=0)),
        ("Drum Punch",dict(deck=1,cal=2,drive=10,head=2,bias=40,enhance=27)),
        ("Thick Bottom",dict(deck=1,cal=2,drive=9,bias=-15,width=80)),
        ("Crushed Break",dict(deck=2,cal=3,drive=16,head=1,enhance=9)),
        ("Dusty Cassette",dict(deck=2,cal=2,drive=10,wow=38,flutter=28,hiss=30,bias=-26,enhance=5)),
        ("Warped Keys",dict(deck=2,cal=0,drive=4,wow=70,flutter=35,hiss=12,width=120)),
        ("Parallel Smash",dict(deck=0,cal=3,drive=20,head=0,mix=40))
    ],{"Master Glue":1,"Drum Punch":-2,"Thick Bottom":-1.5,"Crushed Break":3.5,"Dusty Cassette":-3,"Parallel Smash":2},"level")
