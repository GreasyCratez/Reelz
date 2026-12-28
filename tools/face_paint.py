"""Screen printing in local enclosure coordinates at four times final size."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi
import gc_mark
root=Path(__file__).parent
ink=(19,16,13)
cream=(211,216,174)
yellow=(245,192,13)
S=4
im=Image.new("RGB",(400*S,550*S),cream)
d=ImageDraw.Draw(im)
def sc(p):return tuple(round(v*S) for v in p)
def rect(a,b,c,e,fill=None,w=1.6):
    d.rectangle(sc((a,b,c,e)),fill,ink,round(w*S))
def line(p,w=1.4):
    d.line(sc(p),ink,round(S*w))
def circle(x,y,r,fill=None,w=1.5):
    d.ellipse(sc((x-r,y-r,x+r,y+r)),fill,ink,round(w*S))
def text(x,y,t,h,w,col=ink,face="TitilliumWeb-Black"):
    f=ImageFont.truetype(str(root/"fonts"/(face+".ttf")),200)
    m=Image.new("L",(2400,340))
    ImageDraw.Draw(m).text((0,0),t,font=f,fill=255)
    m=m.crop(m.getbbox()).resize(sc((w,h)),Image.Resampling.LANCZOS)
    im.paste(col,sc((x-w/2,y-h/2,x+w/2,y+h/2)),m)
for r in [0,4]:
    rect(14+r,169+r,386-r,538-r,None,1)
for x in (73,327):
    cx=105 if x==73 else 295
    circle(cx,91,88,cream,2)
    for j in range(3):
        a=2*pi*j/3-pi/2
        pts=[]
        for r in (80,57):
            for k in range(-14,15):
                t=a+k*.017*(1 if r==80 else -1)
                pts.extend([cx+cos(t)*r,91+sin(t)*r])
        line(pts+pts[:2],2)
        if j:
            xx=cx+cos(a)*67
            yy=91+sin(a)*67
            line((xx,yy-12,xx,yy+12),1.1)
            line((xx+4,yy-9,xx+4,yy+9),.8)
    for j in range(3):
        a=(j-1)*.61
        circle(x+42*sin(a),479-42*cos(a),2.7,yellow if j==2 else ink,1)
    for j,t in enumerate(["L","P","H","\u00d8"]):
        a=(-45+30*j)*pi/180
        circle(x+42*sin(a),85-42*cos(a),2.7,yellow if j==2 else ink,1)
        text(x+55*sin(a),85-55*cos(a),t,8 if j<3 else 10,9)
    for y in (203,337):
        circle(x,y,48,yellow)
        circle(x,y,38,cream)
        for j in range(17):
            a=pi*(.75+j*1.5/16)
            circle(x+43*cos(a),y+43*sin(a),2 if j%4==0 else 1.15,ink,.6)
for y,label,w,h in [(85,"Deck",107,26),(203,"Bias",102,25),(337,"Enhance",128,24),(479,"Headroom",137,24)]:
    rect(126,y-21,274,y+21,yellow,2)
    text(200,y-1,label,h,w,ink,"Barlow-BlackItalic")
    line((134,y+15,266,y+15),2.4)
for y in (203,337,479):
    for k in ((-27,) if y==479 else (-27,27)):line((111,y+k,289,y+k),1)
line((253,298,260,302,274,302,279,297,279,273),1.6)
for x in (36,364):
    line((x,242,x,292,x+(-4 if x==36 else 4),298,x+(-4 if x==36 else 4),307))
    line((x,378,x,404,x+(-6 if x==36 else 6),404,x+(-6 if x==36 else 6),418,x,418,x,506))
rect(126,250,274,291,ink)
rect(130,253,270,288,yellow)
text(200,270,"REELZ",26,119)
for x in (168,232):
    for y in (253,287):line((x,y,x+10,y),2)
for x in (126,274):
    circle(x,271,5,ink)
    circle(x,271,2,cream,.5)
line((126,275,126,298,274,298,274,275),3)
rect(137,386,263,433,ink)
for x in (143,205):
    rect(x,393,x+52,426,yellow)
    line((x+21,424,x+37,397),2)
    for j in range(11):line((x+6+j*4,399,x+6+j*4,402+j%2*2),1)
for x in (73,327):
    for j,t in enumerate(["L","P","H"]):
        text(x+(j-1)*27,417+(j!=1)*9,t,11,9)
gc_mark.stamp(im,165*S,504*S,70*S,ink)
im.save(root/"chassis/print.png")

