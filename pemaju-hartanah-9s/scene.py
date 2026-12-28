"""Scene 1: the housing development pops up on the platform. Usage: see kit.py"""
from kit import *

R=5.6
# ---------- ground ----------
b=B(); b.cyl((0,0,-.32),R,R,.64,'white',160,bev=.12); b.cyl((0,0,-.36),R+.02,R+.02,.1,'ring',160)
PLAT=obj(b.mesh('plat'),'plat')
b=B(); b.cyl((0,0,.02),R-.28,R-.28,.05,'grass',160)
for y0,y1 in ((-4.15,-2.78),(.56,1.2)):
    b.prism(clip_band(y0-.1,y1+.1,R-.28),'z',.02,.06,'pave'); b.prism(clip_band(y0,y1,R-.279),'z',.03,.068,'road')
    ym=(y0+y1)/2; x=-5
    while x<4.9:
        if abs(x+.25)<math.sqrt((R-.5)**2-ym*ym)-.3: b.box(x,x+.5,ym-.03,ym+.03,.06,.074,'line',0)
        x+=1
GROUND=obj(b.mesh('ground'),'ground')

# timeline (s): platform 0 | first house 0.75 | row 2.3-3.9 | back row 3.4-4.6 | pins 5.95, title 6.6
def fplat(t):
    e=back((t-.02)/.7,1.3); s=max(e,.001); PLAT.scale=(s,s,s); PLAT.location.z=(1-out(t/.6))*-2
ANIM.append(fplat); ANIM.append(lambda t: (setattr(GROUND,'hide_render',t<=.4),setattr(GROUND,'scale',(max(.01,out((t-.4)/.5)),)*3)))
HX=(-3,-1,1,3)
house(-1,-1.15,.75); house(1,-1.15,1.15); house(-3,-1.15,2.35); house(3,-1.15,2.65)
house(0,2.9,3.35); house(-2,2.9,3.65); house(2,2.9,3.95)
def put(me,x,y,t,rz=0,s=1,z=.06): o=obj(me,'p',(x,y,z),rz); pop(o,t,.5,base=s); return o
for x,y,t,k in ((-4.6,.2,2.9,1),(4.62,.15,3.1,1),(-3.55,3.35,4.25,1),(3.6,3.3,4.35,1),(-4.35,2.35,4.45,0),(4.4,2.3,4.5,0),
                (-2.6,-4.62,3.2,0),(2.5,-4.66,3.35,0),(-4.75,-1.3,2.95,0),(4.75,-1.4,3.15,0),(0,4.85,4.55,1),(-1.7,4.8,4.6,0),(1.7,4.8,4.65,0)):
    put(T1 if k else T2,x,y,t,random.random()*6,1.0 if y<4 else .8)
for x,y,t in ((-1.5,-4.75,3.3),(-.5,-4.85,3.4),(.5,-4.85,3.5),(1.5,-4.75,3.6)): put(BUSH,x,y,t,0,1)
for x,y,t in ((-3.2,-4.3,3.4),(0,-4.38,3.55),(3.2,-4.3,3.7)): put(LAMP,x,y,t,math.pi)
c1=obj(CR,'car',(0,-3.8,.07)); c2=obj(CY,'car',(0,-3.1,.07),math.pi)
def fcar(t):
    for o,t0,xa,xb,d in ((c1,4.0,-3.7,1.9,4.9),(c2,4.6,3.7,-1.6,4.4)):
        s=max(back((t-t0)/.4),0) if t>t0 else 0; o.hide_render=s<.01
        if s>=.01: o.scale=(s,)*3; o.location.x=xa+(xb-xa)*ease((t-t0-.1)/d)
ANIM.append(fcar)
pins=[(obj(PIN,'pin',(x,y,0)),t0,z,k) for x,y,z,t0,k in ((-1,-1.2,2.35,5.95,1.35),(3,-1.2,2.35,6.15,1.1),(-2,2.9,2.35,6.3,1.1),(2,2.9,2.35,6.45,1.1))]
def fpin(t):
    for o,t0,z,k in pins:
        s=max(back((t-t0)/.5,2.4),0)*k if t>t0 else 0; o.hide_render=s<.01
        if s>=.01: o.scale=(s,)*3; o.location.z=z+.12*math.sin((t-t0)*3.6); o.rotation_euler.z=CAM_YAW[0]

ANIM.append(fpin)
def fcam(t):
    e=ease(t/8.6); yaw=math.radians(-20+34*e); el=math.radians(22-2*e); d=45.5-3*out(t/3)-1*e
    tgt=Vector((0,.1,2.45)); CAM_YAW[0]=yaw
    p=tgt+Vector((math.sin(yaw)*math.cos(el),-math.cos(yaw)*math.cos(el),math.sin(el)))*d
    cam.location=p; cam.rotation_euler=(tgt-p).to_track_quat('-Z','Y').to_euler()
ANIM.insert(0,fcam)   # first, so pins face the current camera
title("Hi semua!",4.0,1.3,'white','navy',.82,.12,2.0,True)
title("Satu perkara",4.4,1.3,'yellow','navy',.72,3.45,5.45,True)
title("PEMAJU\nHARTANAH",4.5,2.1,'orange','white',.88,6.6,None)
for x,y,s,d,t0 in ((-.8,.30,.5,-1,.9),(.8,.36,.42,-1,1.2),(.62,.93,.36,-2,1.5),(-.66,.9,.42,-2,1.35)):
    o=obj(CLOUD,'cloud'); ui(o,x,y,d); pop(o,t0,.6,base=s); X=o.location.x
    ANIM.append(lambda t,o=o,X=X,q=t0: setattr(o.location,'x',X+.12*math.sin(t*.9+q*5)))

run()
