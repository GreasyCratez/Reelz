"""Reelz skin: the 3D box on the desk (render_pedal.py) and its Q-Link deck. No change to Q-Link order."""
import argparse
import json
import math
import os
import sys
from pathlib import Path


from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

here = Path(__file__).resolve().parent
sdk = Path(os.getenv("MPC_SDK", here.parents[2]))
sys.path.insert(0, str(sdk / "tools"))
from gen_ui import (  # noqa: E402
    Obj, obj, entry, component_definition as comp, action, button_data, hit_button, HIT_IMAGE,
    knob_filmstrip_data, overlay_component, knob_overlay_data, menu_overlay_data, dump_json,
)

import panel  # noqa: E402
import gc_mark  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("params", type=Path)
ap.add_argument("out", type=Path)
ap.add_argument("--preview", type=Path, required=True)
args = ap.parse_args()
for path in (args.out, args.preview):
    path.mkdir(parents=True, exist_ok=True)

P = json.loads(args.params.read_text(encoding="utf-8"))["params"]
assert len(P) == len(panel.params) and all(p["name"] == q[1] for p, q in zip(P, panel.params)), "tools/panel.py and %s disagree" % args.params
from panel import ID
CHASSIS=here/"chassis"
WARM=(255,244,205)
SHOW={}

def handle(i): return "Parameter %d" % i
def rect(*v): return " ".join(str(int(round(x))) for x in v)
def argb(c): return "ff%02x%02x%02x" % tuple(c[:3])
def norm(i): return SHOW.get(i, P[i]["default"])


assets = {HIT_IMAGE: Image.new("RGBA", (8, 8), (0, 0, 0, 0))}
defs = {"knob overlay": overlay_component("KnobOverlay", knob_overlay_data(False), "ff1a1c1c")}
tabs, links, touch = [], [], []
ACTS = [action("Mouse Down", "Q-Link", "Data", ""), action("Double Click", "Show Overlay", "Data", "knob overlay"),
        action("Enter Pressed", "Show Overlay", "Data", "knob overlay")]


def asset(name, make):
    if name not in assets:
        assets[name] = make()
        assert assets[name].height <= 8192, name
    return name


def frame_of(name, frames, v):
    im = assets[name]
    h = im.height // frames
    f = min(frames - 1, max(0, int(round(v * (frames - 1)))))
    return im.crop((0, f * h, im.width, (f + 1) * h)).convert("RGBA")


def value_label(col, size, just="left"):
    return obj(("version", 1), ("textStyle", obj(
        ("version", 1), ("font", obj(("version", 1), ("name", "Titillium Web"), ("style", "SemiBold"), ("height", float(size)))),
        ("colour", argb(col)), ("justification", just), ("case", "Original"))), ("type", "Value"), ("handleName", "Data"))


def qmap(groups):
    q={13+c-4*r:i for c,g in enumerate(groups) for r,i in enumerate(g)}
    return Obj(("Q-Link %d"%n,q.get(n,-1)) for n in range(1,17))

def image(name):return Image.open(CHASSIS/name).convert("RGBA")

A=json.loads((CHASSIS/"anchors.json").read_text())
PATCH=A["patch"]
TRIM=5                      # rows of knobs sit 118 px apart: trimmed so no two touch areas overlap
plate=image("pedal.png")
desk=image("desk.png")
under=desk.copy()
under.alpha_composite(plate)

round_edge=Image.new("L",(PATCH,PATCH))
ImageDraw.Draw(round_edge).ellipse((7,5,PATCH-7,PATCH-5),255)
round_edge=round_edge.filter(ImageFilter.GaussianBlur(5))

def turning(key,x0,y0,n):
    """A pedal knob's strip: only the pixels that differ from the empty plate, so no patch edge ever shows."""
    base=under.crop((x0,y0,x0+PATCH,y0+PATCH))
    strip=Image.new("RGBA",(PATCH,(PATCH-2*TRIM)*n))
    for k in range(n):
        f=under.copy().crop((x0,y0,x0+PATCH,y0+PATCH))
        f.alpha_composite(image("knobs/%s_%02d.png"%(key,k)))
        diff=ImageChops.difference(f.convert("RGB"),base.convert("RGB")).split()
        m=ImageChops.lighter(ImageChops.lighter(diff[0],diff[1]),diff[2])
        m=m.filter(ImageFilter.MedianFilter(3)).point(lambda v:0 if v<10 else min(255,(v-9)*24)).filter(ImageFilter.MaxFilter(3))
        m=ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(.7)),round_edge)
        f.putalpha(m)
        strip.paste(f.crop((0,TRIM,PATCH,PATCH-TRIM)),(0,k*(PATCH-2*TRIM)))
    return strip

def dial(cap):
    strip=Image.new("RGBA",(88,88*41))
    for k in range(41):strip.paste(image("knobs/deck_%s_%02d.png"%(cap,k)),(0,88*k))
    return strip

WOOD=(18,10,4)
GOLD=(242,192,57)
EDGE=(150,135,100)
INK=(28,22,14)
PX=int(max(x for x in range(640) if plate.getchannel("A").crop((x,0,x+1,628)).getextrema()[1]>200))+20
PY=26
PW,PH=1280-26-PX,628-2*PY
bg=desk.copy()
kids=[]
def shadow(b,dx,dy,blur,opacity):
    m=Image.new("RGBA",bg.size)
    ImageDraw.Draw(m).rounded_rectangle((b[0]+dx,b[1]+dy,b[2]+dx,b[3]+dy),18,(*WOOD,opacity))
    bg.alpha_composite(m.filter(ImageFilter.GaussianBlur(blur)))
deck_box=(PX,PY,PX+PW,PY+PH)
shadow(deck_box,7,10,13,120)
shadow(deck_box,2,3,3,165)
# the deck: a dark speckled sheet with a metal edge and four screws
grit=Image.effect_noise((PW,PH),18).point(lambda v:v)
sheet=Image.merge("RGB",[grit.point(lambda v,c=c:max(0,min(255,c+(v-128)//6))) for c in (31,29,26)]).convert("RGBA")
mask=Image.new("L",(PW,PH))
ImageDraw.Draw(mask).rounded_rectangle((0,0,PW-1,PH-1),18,255)
sheet.putalpha(mask)
bg.alpha_composite(sheet,(PX,PY))
d=ImageDraw.Draw(bg)
d.rounded_rectangle(deck_box,18,None,(118,108,88),2)
d.rounded_rectangle((PX+6,PY+6,PX+PW-6,PY+PH-6),13,None,(66,60,49),1)
for x in (PX+15,PX+PW-15):
    for y in (PY+15,PY+PH-15):
        d.ellipse((x-6,y-6,x+6,y+6),(170,165,150),(70,66,58),1)
        d.line((x-4,y-2,x+4,y+2),(50,46,40),2)

def font(face,h):return ImageFont.truetype(str(here/"fonts"/(face+".ttf")),h)
def label(x,y,t,h,col=WARM,face="BarlowSemiCondensed-SemiBold",anchor="mm"):
    d.text((x,y),t,font=font(face,h),fill=col,anchor=anchor)
BLACK="TitilliumWeb-Black"
label(PX+32,PY+29,"THE MACHINE",30,WARM,BLACK,"lm")
label(PX+536,PY+29,"Q-LINK COLUMNS",18,(178,168,140),anchor="rm")
d.line((PX+28,PY+51,PX+536,PY+51),GOLD,2)

asset("dark.png",lambda:dial("black"))
asset("ivory.png",lambda:dial("cream"))
CW,GAP,PITCH=166,8,120
boxes,groups,cells=[],[],[]
for c,(title,ids) in enumerate(panel.pages["TAPE"]):
    x=PX+22+c*(CW+GAP)
    label(x+CW//2,PY+71,["TRANSPORT","RECORDER","PRINT"][c],23,GOLD,BLACK)
    if c:d.line((x-GAP//2,PY+62,x-GAP//2,PY+PH-20),(70,63,50),1)
    groups.append(ids)
    boxes.append(rect(x,PY+86,CW,PITCH*4+2))
    for j,i in enumerate(ids):
        y=PY+88+j*PITCH
        cells.append((i,x,y))
        for z in range(11):
            a=math.radians(z*27-135)
            d.line([(x+CW//2+r*math.sin(a),y+38-r*math.cos(a)) for r in (34,39)],GOLD if z==5 else EDGE,2)
        ox,oy=x+CW//2,y+38
        d.ellipse((ox-30,oy-30,ox+30,oy+30),GOLD,(20,16,10),2)
        d.ellipse((ox-24,oy-24,ox+24,oy+24),(66,60,48),(20,16,10),1)
        label(x+CW//2,y+81,P[i]["name"].upper(),22,(236,230,208))
        d.rounded_rectangle((x+17,y+92,x+CW-17,y+118),6,(9,8,8),(86,78,62),1)

# the card: what the choices do
CX,CY0,CX1,CY1=PX+550,PY+16,PX+PW-16,PY+PH-16
shadow((CX,CY0,CX1,CY1),3,5,4,150)
d=ImageDraw.Draw(bg)
d.rounded_rectangle((CX,CY0,CX1,CY1),10,(226,224,188),(120,108,80),2)
d.rounded_rectangle((CX+6,CY0+6,CX1-6,CY1-6),7,None,INK,1)
d.rectangle((CX+14,CY0+14,CX1-14,CY0+50),GOLD,INK,2)
label((CX+CX1)//2,CY0+32,"HOW IT ROLLS",23,INK,BLACK)
y=CY0+70
def head(t):
    global y
    label(CX+16,y,t,17,(150,48,20),BLACK,"lm")
    d.line((CX+16,y+13,CX1-16,y+13),INK,1)
    y+=28
def row(k,v):
    global y
    label(CX+16,y,k,18,INK,BLACK,"lm")
    label(CX+116,y,v,18,INK,anchor="lm")
    y+=23
head("DECK")
row("MASTER","open and clean")
row("STUDIO","softer on top")
row("CASSETTE","dark, gritty")
row("BYPASS","tape off")
y+=4
head("CALIBRATION")
row("OPEN","keeps peaks")
row("PUNCH","attack gets by")
row("THICK","more low end")
row("CRUSH","squashed hard")
y+=4
head("ON THE BOX")
for t in ("Turn one knob of a pair,","both channels follow.","","Wow is the slow drift,","flutter the fast shake."):
    label(CX+16,y,t,18,INK,anchor="lm")
    y+=21 if t else 10
assert y<CY1-48,y
gc_mark.stamp(bg,(CX+CX1)//2-45,CY1-46,90,INK)
bg.alpha_composite(plate)

def widget(key,i,x,y,w,h,kx,ky,s,file,n,deck):
    sh=s if deck else h
    nodes=[entry("focus","Focus",obj(("version",1),("backgroundColour","14ffffff"),("outlineColour","ffffd45e"),("backgroundInset",1.),("outlineThickness",2.)),rect(0,0,w,h),"No","Show","WhenFocussed"),
           entry("knob","Knob",knob_filmstrip_data(file,n),rect(kx,ky,s,sh),"No","Show","Always")]
    if deck:
        nodes.append(entry("value","Label",value_label(WARM,24,"horizontallyCentred verticallyCentred"),rect(17,92,w-34,27),"No","Show","Always"))
    if key not in defs:defs[key]=comp(ACTS,nodes,"00000000")
    kids.append(entry("%s %d %d"%(P[i]["name"],x,y),key,obj(("version",1),("handleName","Data")),rect(x,y,w,h),"Yes","Hide","Always",remap=[("Data",handle(i))]))

shot=bg.copy()
for pid,name in (("deck","deck"),("bias","bias"),("enhance","enhance"),("head","head")):
    i=ID[pid]
    n={"deck":4,"head":3}.get(name,41)
    for tag in "LR":
        x0,y0=A["knobs"][name+tag]
        file=asset("p_%s%s.png"%(name,tag),lambda:turning(name+tag,x0,y0,n))
        widget("p_"+name+tag,i,x0,y0+TRIM,PATCH,PATCH-2*TRIM,0,0,PATCH,file,n,False)
        shot.alpha_composite(frame_of(file,n,norm(i)),(x0,y0+TRIM))
for i,x,y in cells:
    cap="ivory" if P[i]["choices"] else "dark"
    widget("d_"+cap,i,x,y,CW,PITCH,CW//2-44,-6,88,cap+".png",41,True)
    shot.alpha_composite(frame_of(cap+".png",41,norm(i)),(x+CW//2-44,y-6))
    ImageDraw.Draw(shot).text((x+CW//2,y+105),P[i]["display"],font=font("BarlowSemiCondensed-SemiBold",24),fill=WARM,anchor="mm")
assets["pedal.png"]=bg.convert("RGB")
shot.convert("RGB").save(args.preview/"Reelz - PEDAL (clean).png")
x0,y0,x1,y1=[int(v) for v in A["box"]]
side=max(x1-x0,y1-y0)
shot.crop((x0-4,y0,x1+4,y1)).convert("RGB").save(args.params.parent/"tile_art.png")
for b in boxes:
    x,y,w,h=map(int,b.split())
    ImageDraw.Draw(shot).rectangle((x,y,x+w,y+h),None,"#59dcff",3)
shot.convert("RGB").save(args.preview/"Reelz - PEDAL.png")
tabs.append(obj(("version",1),("tabName","TAPE"),("fnKeyIndex",0),("fnKeySubIndex",0),
                ("componentDefinition",comp([],kids,"ff5e4330",bg_image="pedal.png")),("qlinkBoundsData",boxes)))
links.append(obj(("Tab",1),("SubTab",1),("Bank Direction","Column"),("Q-Links",qmap(groups))))
total = 0
for name, im in assets.items():
    im.save(args.out / name, optimize=True)
    if name!="pedal.png":
        total += im.width * im.height * 4
print("skin: %d images, film strips and pictures unpack to %.1f MB (pages %.1f MB)" % (len(assets), total / 1e6, len(tabs) * bg.width * bg.height * 4 / 1e6))

strings = [obj(("key", handle(p["index"])), ("value", p["choices"])) for p in P if p["choices"] and panel.params[p["index"]][6] == "choice"]
info = obj(("version", 1), ("type", "CompleteDescription"))
tui = obj(("version", 1), ("componentDefinitions", obj(("version", 2), ("importFiles", []),
                                                       ("localComponentDefinitions", [obj(("key", k), ("value", v)) for k, v in defs.items()]))),
          ("replacementStrings", strings), ("info", info), ("tabs", tabs))
q = obj(("version", 4), ("info", info), ("Screen Mode Q-Links", obj(("version", 4), ("map", links))),
        ("Program Mode Q-Links", qmap([[ID[k] for k in col] for col in panel.PROGRAM_KNOBS])))
for fn, data in (("TUI", obj(("pageData", tui))), ("Q-Links", q)):
    (args.out / (fn + ".json")).write_text(dump_json(data) + "\n", encoding="utf-8")

