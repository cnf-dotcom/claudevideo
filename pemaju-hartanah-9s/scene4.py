"""Scene 4 (8 s, closing): zoom in on the terrace house; smartphone, message icon and golden key bounce in; welcome sign + confetti. Usage: see kit.py"""
from kit import *
for a in [('gold','#F7A400',.28,0,.7),('go','#0BA648',.45),('body','#1B2430',.3),('screen','#A9E4E8',.5),('mint','#9BE8A8',.5),('glass','#1D5668',.08),('pink','#FF4F8B',.5),('sky','#2A8CFF',.5)]: mat(*a)
soft_fill(); R=5.6; HS=2.5
# voice-over starts at 0.9 s (0.79 + word time): mencari 1.98 | rumah 2.44 | hubungi 3.46 | kami 3.87 | maklumat 4.52 | lanjut 4.95-5.48
T_Q,T_PH,T_MSG,T_KEY,T_WEL=1.92,3.36,4.05,4.72,5.6

# ---------- camera: smooth zoom in ----------
def fcam(t):
    yaw=math.radians(-15+24*ease(t/8)); el=math.radians(18-2*ease(t/4)); d=58-15.5*ease(t/3.3)-1.6*ease((t-3)/5)
    tgt=Vector((0,0,3.3+.9*(1-ease(t/3.3)))); CAM_YAW[0]=yaw; p=tgt+Vector((math.sin(yaw)*math.cos(el),-math.cos(yaw)*math.cos(el),math.sin(el)))*d
    cam.location=p; cam.rotation_euler=(tgt-p).to_track_quat('-Z','Y').to_euler()
ANIM.insert(0,fcam)

# ---------- platform, garden, house ----------
r=R-.28
b=B(); b.cyl((0,0,-.32),R,R,.64,'white',160,bev=.12); b.cyl((0,0,-.36),R+.02,R+.02,.1,'ring',160); PLAT=obj(b.mesh('plat'),'plat')
b=B(); b.cyl((0,0,.02),r,r,.05,'grass',160)
def strip(w,z0,z1,m,r):
    n=40; pts=[(-w+2*w*i/n,-math.sqrt(r*r-(-w+2*w*i/n)**2)) for i in range(n+1)]; b.prism(pts+[(w,-3),(-w,-3)],'z',z0,z1,m)
strip(2.5,.02,.1,'pave',r-.04); strip(2.27,.03,.115,'drive',r); GROUND=obj(b.mesh('ground'),'ground')
def fplat(t): s=max(back(t/.65,1.3),.001); PLAT.scale=(s,)*3; PLAT.location.z=(1-out(t/.55))*-2
ANIM.append(fplat); ANIM.append(lambda t:(setattr(GROUND,'hide_render',t<=.3),setattr(GROUND,'scale',(max(.01,out((t-.3)/.45)),)*3)))
Yd,Bo,Ro=build_house(hero=True); root=bpy.data.objects.new('root',None); COL.objects.link(root); root.scale=(HS,)*3; root.location=(0,.25,.045)
y_,b_,r_=obj(Yd,'yard',parent=root),obj(Bo,'body',parent=root),obj(Ro,'roof',parent=root); pop(y_,.45,.4); pop(b_,.57,.5,axis='z')
def froof(t):
    q=(t-.79)/.55; r_.hide_render=q<=0
    if q>0: e=back(q,1.4); k_=.35+.65*out(q*1.7); r_.location.z=(1-e)*1.1; r_.scale=(k_,)*3
    u=t-T_WEL; j=.035*math.sin(u*12)*math.exp(-u*3) if u>0 else 0; root.scale=(HS*(1-j*.6),HS*(1-j*.6),HS*(1+j))    # happy little bounce at the end
ANIM.append(froof)
def flowers(c):
    bb=B()
    for i in range(7):
        a=i*.9; x,y=.32*math.cos(a)*(i>0),.22*math.sin(a)*(i>0); h=.26+.05*(i%3); bb.cyl((x,y,h/2),.014,.014,h,'leaf',8); bb.ball((x,y,h),.075,c,sub=2); bb.ball((x,y-.05,h+.03),.035,'yellow' if c!='yellow' else 'white',sub=2)
    return bb.mesh('fl')
FL=[flowers(c) for c in ('pink','yellow','red')]
def put(me,x,y,t,s=1,rz=0): pop(obj(me,'p',(x,y,.06),rz),t,.5,base=s)
for x,y,t,s,m in ((-3.7,2.7,.95,2.0,T1),(3.7,2.7,1.0,2.0,T1),(-2.6,4.0,1.05,1.7,T2),(2.6,4.0,1.1,1.7,T2),(-4.5,.9,1.12,1.5,T2),(4.5,.9,1.18,1.5,T2)): put(m,x,y,t,s,x)
for i,(x,y) in enumerate(((-3.1,-3.6),(3.1,-3.6),(-3.7,-2.6),(3.7,-2.6),(-4.35,-1.5),(4.35,-1.5))): put(FL[i//2],x,y,1.2+.07*i,1.7)
for x,y,t in ((-3.2,-1.6,1.3),(3.2,-1.6,1.36)): put(BUSH,x,y,t,1.5)

# ---------- smartphone with a chat ----------
def rect(w,h,x=0,y=0): return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
def flat(pts,m,par,z,rr=.05,ext=.008): o=shape(rnd(pts,rr,6),m,ext,.006); o.parent=par; o.location.z=z; return o
PH=shape(rnd(rect(1.16,2.3),.2,8),'body',.05,.035); parts=[flat(rect(1.04,2.16),'screen',PH,.085,.14),flat(rect(1.04,.36,0,.9),'go',PH,.1,.12),flat(rect(.3,.05,0,1.03),'body',PH,.12,.02)]
tx=text('JUBIMAS',.17,'white',PH,(0,.85,.12),.006); tx.data.bevel_depth=.002; parts.append(tx)
HOUSE=[(-.2,-.17),(.2,-.17),(.2,.04),(.28,.04),(0,.25),(-.28,.04),(-.2,.04)]
def bubble(pts,m,x,y,dt,kids):
    o=flat(pts,m,PH,.105,.07); o.location.x=x; o.location.y=y
    for c in kids: c.parent=o
    grp=[o,*[c for k_ in kids for c in (k_,*k_.children_recursive)]]
    def f(t):
        s=max(back((t-T_PH-dt)/.35,2.2),0) if t>T_PH+dt else 0
        for c in grp: c.hide_render=s<.01 or PH.hide_render; c.visible_shadow=False
        if s>=.01: o.scale=(s,s,1)
    ANIM.append(f)
h=shape(rnd(HOUSE,.015,3),'orange',.012,.006); h.location=(0,-.01,.03); d_=shape(rect(.09,.13,0,-.1),'white',.006,.003); d_.parent=h; d_.location.z=.02
b1=text('Hai!',.17,'navy',None,(0,0,.02),.006); b1.data.bevel_depth=.001
bub=[]
KIDS=parts
# ---------- message icon: green bubble with typing dots ----------
arc=[(.62*math.cos(a),.5*math.sin(a)) for a in [math.radians(-118+i*(344/60)) for i in range(61)]]
MSG=shape(arc+[(-.52,-.66)],'white',.05,.04); M2=shape([(x*.87,y*.87) for x,y in arc]+[(-.42,-.53)],'go',.06,.03); M2.parent=MSG; M2.location.z=.05
dots=[]
for i in range(3):
    bb=B(); bb.ball((0,0,0),.082,'white',(1,1,.6)); o=obj(bb.mesh('dot'),'dot'); o.parent=MSG; o.location=(-.24+.24*i,.0,.17); dots.append(o)
ANIM.append(lambda t:[setattr(o.location,'y',.075*max(0,math.sin((t-T_MSG)*7-i*.9))) for i,o in enumerate(dots)])
KEY=build_key()
item(PH,-.665,.0,T_PH,1.02,6,1,parts); item(MSG,.02,.205,T_MSG,.9,0,1,(M2,*dots)); item(KEY,.72,-.01,T_KEY,.86,-17)
bubble(rect(.78,.62),'white',-.08,.32,.5,[h]); bubble(rect(.56,.27),'mint',.2,-.2,.95,[b1])
btn=flat(rect(.84,.3,0,-.8),'orange',PH,.105,.13); bt=text('HUBUNGI',.15,'white',btn,(0,-.8,.02),.006); bt.data.bevel_depth=.002
def fbtn(t):
    btn.hide_render=bt.hide_render=PH.hide_render; btn.visible_shadow=bt.visible_shadow=False
    s=1+.06*math.sin((t-T_PH)*8); btn.scale=(s,s,1); btn.location.y=.8*(s-1)
ANIM.append(fbtn)
random.seed(11); burst(-.665,.0,T_PH+.12,8); burst(.02,.205,T_MSG+.12,6); burst(.72,-.01,T_KEY+.12,8)

# ---------- signs, welcome plate, confetti ----------
title("CARI RUMAH\nBAHARU?",4.4,2.0,'white','navy',.76,T_Q,T_PH-.24)
title("HUBUNGI\nKAMI!",4.3,2.05,'orange','white',.92,T_PH,None)
wr=bpy.data.objects.new('wr',None); COL.objects.link(wr); wr.location=(0,-4.75,.1); W_=label('SELAMAT DATANG',wr,(0,0,.5),.56,w=5.6,cardm='yellow',h=.95)
def fwel(t):
    s=max(back((t-T_WEL)/.55,2.2),0) if t>T_WEL else 0
    for c in W_: c.hide_render=s<.01
    if s>=.01: wr.scale=(s,)*3; wr.rotation_euler.z=CAM_YAW[0]*.8
ANIM.append(fwel)
CONF=[]
for c in ('yellow','red','orange','sky','pink','white'):
    bb=B(); bb.box(-.06,.06,-.035,.035,-.006,.006,c,0); CONF.append(bb.mesh('cf'))
for i in range(90):
    o=obj(CONF[i%6],'cf'); ui(o,0,0,random.uniform(-1.5,.3)); side=-1 if i%2 else 1; a=random.uniform(.9,1.45); v=random.uniform(4.5,9.5); sp=[random.uniform(-7,7) for _ in range(3)]; ph=random.random()*6; t0=T_WEL+random.uniform(0,.35); x0=side*-2.95
    def f(t,o=o,side=side,a=a,v=v,sp=sp,ph=ph,t0=t0,x0=x0):    # two poppers from the lower corners, then it flutters down
        u=t-t0; o.hide_render=u<=0
        if u>0:
            e=(1-math.exp(-1.9*u))/1.9; o.location.x=x0+side*v*math.cos(a)*e*1.5+.12*math.sin(u*3+ph); o.location.y=-3.2+v*math.sin(a)*e*1.55-.75*u*u*.6
            o.rotation_euler=tuple(ph+q*u for q in sp); o.scale=(1.7,)*3
    ANIM.append(f)
clouds(); run()
