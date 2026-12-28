"""Blender 5.1, run with -b -P tools/transport.py."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from gz_blend import *
def block(x,y,z,w,h,t,m,b=.025):
    return box("housing",(x,y,z),(w,h,t),m,b)
def disk(x,y,z,r,m,h=.05):
    return lathe(s,"turned",x,y,z,[(0,r*.96,0),(.01,r,0),(h-.009,r,0),(h,r*.96,0)],m,seg=96)
def bar(x,y,z,X,Y,w,m):
    a=block((x+X)/2,(y+Y)/2,z,math.hypot(X-x,Y-y),w,.025,m,.006)
    a.rotation_euler.z=math.atan2(Y-y,X-x)
for i in range(3):
    s=setup_scene(390,450,56,.9)
    def mat(c,k=0,r=.4):return material("finish",srgb(c),k,r)
    black=mat((27,26,26)); steel=mat((209,211,216),.8,.26);gold=mat((232,156,63),.65)
    tape=mat((76,39,26));red=mat((249,64,31));ivory=mat((249,226,168))
    case=mat([(185,190,191),(50,65,69),(215,135,40)][i],.35)
    rim=[steel,gold,ivory][i]
    block(0,0,-.38,9,9,.1,black)
    block(0,0,-.1,3.64,4.26,.35,case,.1)
    for d in (-1,1):
        block(d*1.79,0,0,.145,4.23,.36,wood("side",(52,24,16),(105,53,22),(147,86,50)),.045)
        for y in (-1.95,1.94):
            disk(d*1.59,y,.08,.05,steel)
            bar(d*1.59-.03,y-.02,.14,d*1.59+.03,y+.02,.01,black)
    if i==2:
        block(0,.69,.15,3.15,1.99,.14,black,.11)
        block(0,.82,.23,2.94,1.45,.04,ivory)
        block(0,.82,.26,2.5,.84,.05,black,.15)
        for y in (1.39,1.29,1.19):block(0,y,.26,2.91,.05,.03,red)
    for d in (-1,1):
        x=d*(.86 if i<2 else .7)
        y=.86
        r=[.813,.75,.36][i]
        disk(x,y,.29,r,black)
        disk(x,y,.36,r*.95,rim)
        for j in range(3 if i<2 else 6):
            a=math.tau*j/(3 if i<2 else 6)+d*.32
            dx,dy=math.cos(a),math.sin(a)
            disk(x+r*.64*dx,y+r*.64*dy,.412,r*.27,tape,.023)
            disk(x+r*.64*dx,y+r*.64*dy,.436,r*.23,black,.023)
        disk(x,y,.42,r*.35,steel)
        disk(x,y,.47,r*.27,black)
        disk(x,y,.52,.074,steel)
        if i<2:
            bar(x+d*.63,y-.14,.26,d*1.29,-.34,.035,tape)
        disk(d*1.26,-.32,.15,.16,black,.23)
        disk(d*1.26,-.32,.39,.112,steel)
        disk(d*1.26,-.32,.44,.04,black)
    bar(-1.26,-.45,.29,1.26,-.45,.04,tape)
    block(0,-.32,.3,1.83,.54,.35,black,.09)
    block(0,-.29,.484,1.67,.075,.02,rim)
    block(0,-1.31,.12,3.27,1.3,.16,black,.08)
    for d in (-1,1):
        x=d*.69
        block(x,-1.08,.22,1.2,.57,.075,steel)
        block(x,-1.08,.26,1.14,.51,.05,ivory)
        for j in range(-9,10):
            a=j*.097
            bar(x+.48*math.sin(a),-1.43+.48*math.cos(a),.3,x+.54*math.sin(a),-1.43+.54*math.cos(a),.017,red if j>5 else black)
        bar(x,-1.32,.328,x-.38,-1.05,.018,black)
        disk(x,-1.3,.33,.066,black)
    for j in range(6):
        x=(j-2.5)*.398
        block(x,-1.676,.28,.36,.32,.15,red if j==5 else steel)
        if j==5:disk(x,-1.68,.36,.055,black)
        else:bar(x-.07,-1.67,.36,x+.07,-1.67,.02,black)
    lamp("key",(-4,3,6),220,(1,.92,.83),4,2)
    lamp("rim",(4,-2,4),120,(.83,.93,1),2,4)
    lamp("strip",(0,4,3),80,(1,.94,.78),5,.6)
    bpy.ops.object.camera_add(location=(0,-ST*20,CT*20),rotation=(T,0,0))
    s.camera=bpy.context.object
    s.camera.data.type="ORTHO"
    s.camera.data.ortho_scale=4.65
    s.render.filepath=str(OUT/("transport_%02d.png"%i))
    bpy.ops.render.render(write_still=True)
