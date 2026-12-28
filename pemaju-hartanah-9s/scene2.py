"""Scene 2 (7 s): one terrace house on the platform; golden key, green checkmark and price tag bounce in beside it. Usage: see kit.py"""
from kit import *
mat('gold','#F7A400',.28,0,.7); mat('green','#0BA648',.5); mat('tag','#E01F2D',.55); mat('glass','#1D5668',.08)
for l in [o for o in COL.objects if o.type=='LIGHT' and o.data.type=='AREA']:   # push the front fill back so it lights signs and house evenly
    l.location=(8,-62,14); l.data.size=33; l.data.energy=7500; l.rotation_euler=(-Vector(l.location)).to_track_quat('-Z','Y').to_euler()
R=5.6; HS=2.5
# voice-over starts at 0.8 s (0.69 + word time): rumah 1.55 | terus 2.31 | pemaju 3.07 | harga 4.11 | tapak 4.46
T_KEY,T_CHK,T_TAG=1.5,2.3,4.08

# ---------- platform, lawn, driveway ----------
b=B(); b.cyl((0,0,-.32),R,R,.64,'white',160,bev=.12); b.cyl((0,0,-.36),R+.02,R+.02,.1,'ring',160); PLAT=obj(b.mesh('plat'),'plat')
b=B(); b.cyl((0,0,.02),R-.28,R-.28,.05,'grass',160); r=R-.28
def strip(w,z0,z1,m,r):
    n=40; pts=[(-w+2*w*i/n,-math.sqrt(r*r-(-w+2*w*i/n)**2)) for i in range(n+1)]; b.prism(pts+[(w,-3),(-w,-3)],'z',z0,z1,m)
strip(2.5,.02,.1,'pave',r-.04); strip(2.27,.03,.115,'drive',r); GROUND=obj(b.mesh('ground'),'ground')
def fplat(t): s=max(back(t/.65,1.3),.001); PLAT.scale=(s,)*3; PLAT.location.z=(1-out(t/.55))*-2
ANIM.append(fplat); ANIM.append(lambda t:(setattr(GROUND,'hide_render',t<=.3),setattr(GROUND,'scale',(max(.01,out((t-.3)/.45)),)*3)))

# ---------- house ----------
Yd,Bo,Ro=build_house(hero=True); root=bpy.data.objects.new('root',None); COL.objects.link(root); root.scale=(HS,)*3; root.location=(0,.25,.045)
y_,b_,r_=obj(Yd,'yard',parent=root),obj(Bo,'body',parent=root),obj(Ro,'roof',parent=root)
pop(y_,.5,.4); pop(b_,.62,.5,axis='z')
def froof(t):
    q=(t-.84)/.55; r_.hide_render=q<=0
    if q>0: e=back(q,1.4); k_=.35+.65*out(q*1.7); r_.location.z=(1-e)*1.1; r_.scale=(k_,)*3
ANIM.append(froof)
def put(me,x,y,t,s=1,rz=0): pop(obj(me,'p',(x,y,.06),rz),t,.5,base=s)
for x,y,t,s,m in ((-3.7,2.7,1.0,2.0,T1),(3.7,2.7,1.1,2.0,T1),(-2.6,4.0,1.15,1.7,T2),(2.6,4.0,1.2,1.7,T2),(-4.4,1.0,1.2,1.5,T2),(4.4,1.0,1.28,1.5,T2)): put(m,x,y,t,s,x)
for x,y,t in ((-3.25,-3.0,1.2),(3.25,-3.0,1.3),(-3.9,-1.7,1.28),(3.9,-1.7,1.36)): put(BUSH,x,y,t,1.6)

# ---------- camera ----------
def fcam(t):
    e=ease(t/7); yaw=math.radians(-13+24*e); el=math.radians(17); d=43.5-2.5*out(t/2)-1.2*e
    tgt=Vector((0,0,3.3)); CAM_YAW[0]=yaw; p=tgt+Vector((math.sin(yaw)*math.cos(el),-math.cos(yaw)*math.cos(el),math.sin(el)))*d
    cam.location=p; cam.rotation_euler=(tgt-p).to_track_quat('-Z','Y').to_euler()
ANIM.insert(0,fcam)

# ---------- infographic items (camera space: x right, y up, z towards viewer) ----------
def shape(pts,m,ext=.06,bev=.03,holes=()):
    c=bpy.data.curves.new('shape','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=4
    for pp in (pts,*holes):
        sp=c.splines.new('POLY'); sp.points.add(len(pp)-1); sp.use_cyclic_u=True
        for i,(x,y) in enumerate(pp): sp.points[i].co=(x,y,0,1)
    c.materials.append(MATS[m]); o=bpy.data.objects.new('shape',c); COL.objects.link(o); return o
def circ(x,y,r,n=40): return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def rnd(poly,r=.12,n=7):   # polygon with rounded corners
    P=[Vector(p) for p in poly]; o=[]
    for i,p in enumerate(P):
        a=p+(P[i-1]-p).normalized()*r; c=p+(P[(i+1)%len(P)]-p).normalized()*r
        o+=[tuple((1-s)**2*a+2*s*(1-s)*p+s*s*c) for s in [j/n for j in range(n+1)]]
    return o
def torus(bb,c,R0,r0,m,rot=None):
    t=bmesh.new(); N,M=56,18; g=[]
    for i in range(N):
        a=2*math.pi*i/N; g.append([t.verts.new(((R0+r0*math.cos(q))*math.cos(a),(R0+r0*math.cos(q))*math.sin(a),r0*math.sin(q))) for q in [2*math.pi*j/M for j in range(M)]])
    for i in range(N):
        for j in range(M): t.faces.new((g[i][j],g[(i+1)%N][j],g[(i+1)%N][(j+1)%M],g[i][(j+1)%M]))
    if rot: bmesh.ops.transform(t,matrix=rot.to_4x4(),verts=t.verts)
    bmesh.ops.translate(t,vec=Vector(c),verts=t.verts); bmesh.ops.recalc_face_normals(t,faces=t.faces[:]); bb._merge(t,m,True)
RX=Matrix.Rotation(math.pi/2,3,'X')
b=B(); torus(b,(0,.55,0),.38,.115,'gold'); b.cyl((0,-.4,0),.085,.085,1.15,'gold',32,rot=RX)
b.cyl((0,.1,0),.15,.15,.09,'gold',32,rot=RX); b.cyl((0,-.02,0),.125,.125,.06,'gold',32,rot=RX); b.ball((0,-.97,0),.085,'gold')
for y0,w in ((-.62,.3),(-.79,.22),(-.95,.33)): b.box(.03,.03+w,y0,y0+.115,-.055,.055,'gold',.02)
b.prism([(-.13,.4),(.13,.4),(.13,.57),(.19,.57),(0,.75),(-.19,.57),(-.13,.57)],'z',-.05,.05,'gold')
KEY=obj(b.mesh('key'),'key')
b=B(); b.cyl((0,0,0),.56,.56,.16,'green',72,bev=.05); torus(b,(0,0,.03),.56,.075,'white'); CHK=obj(b.mesh('chk'),'chk')
tick=shape(rnd([(-.3,.02),(-.19,.13),(-.07,.0),(.2,.28),(.31,.17),(-.07,-.22)],.03,3),'white',.03,.015); tick.parent=CHK; tick.location=(0,-.02,.13)
TAG=shape(rnd([(-.58,-.8),(.58,-.8),(.58,.32),(.24,.74),(-.24,.74),(-.58,.32)],.14),'tag',.05,.035,(circ(0,.5,.105),))
rim=shape(circ(0,.5,.18),'white',.012,.012,(circ(0,.5,.125),)); rim.parent=TAG; rim.location.z=.1
rm=text('RM',.62,'white',TAG,(0,-.24,.13),.03)
for (x0,x1) in ((-.4,.4),): 
    ln=shape(rnd([(x0,-.03),(x1,-.03),(x1,.03),(x0,.03)],.025,3),'yellow',.012,.01); ln.parent=TAG; ln.location=(0,-.6,.1)
b=B(); torus(b,(0,.82,0),.32,.03,'yellow',Matrix.Rotation(math.radians(70),3,'Y')); loop=obj(b.mesh('loop'),'loop'); loop.parent=TAG
def item(o,x,y,t0,base,rot,spin=1,kids=()):
    ui(o,x,y,.6); Y0=o.location.y
    for c in (o,*kids): c.visible_shadow=False
    def f(t):
        q=(t-t0)/.62; o.hide_render=q<=0.01
        for c in kids: c.hide_render=o.hide_render
        if q<=0.01: return
        s=max(back(q,2.3),.01)*base; u=t-t0; o.scale=(s,)*3
        hop=abs(math.sin(u*math.pi/.5))*.42*math.exp(-u*2.6) if u>.3 else 0     # bounces that die away
        o.location.y=Y0+hop+.05*math.sin(u*2.2)
        o.rotation_euler=(0,(1-out(q/1.5))*-2*math.pi*spin+math.radians(16)*math.sin(u*1.9),math.radians(rot+5*math.sin(u*2.4)*math.exp(-u*.5)))
    ANIM.append(f)
KX,KY,CX,CY,GX,GY=-.735,-.02,-.02,.225,.70,-.02
item(KEY,KX,KY,T_KEY,.8,17); item(CHK,CX,CY,T_CHK,.82,0,1,(tick,)); item(TAG,GX,GY,T_TAG,.86,-10,1,(rm,rim,ln,loop))
star=[(.5*q*math.cos(math.pi*i/4),.5*q*math.sin(math.pi*i/4)) for i in range(8) for q in ((1 if i%2==0 else .28),)]
for x,y,t0,n in ((KX,KY,T_KEY,6),(CX,CY,T_CHK,6),(GX,GY,T_TAG,8)):
    for i in range(n):
        a=2*math.pi*(i+.3)/n; o=shape(star,'yellow' if i%2 else 'white',.02,.012); ui(o,x,y,.3); o0=o.location.copy(); sz=random.uniform(.22,.36)
        def f(t,o=o,o0=o0,a=a,t0=t0+.12,sz=sz):
            q=(t-t0)/.75; o.hide_render=not 0<q<1
            if 0<q<1: d=.45+.75*out(q); s=sz*math.sin(math.pi*q)+.001; o.scale=(s,)*3; o.location=(o0.x+d*math.cos(a),o0.y+d*math.sin(a),o0.z); o.rotation_euler.z=q*2
        ANIM.append(f)

# ---------- signs + clouds ----------
title("RUMAH\nBAHARU",4.0,2.0,'white','navy',.84,T_KEY,T_CHK-.24)
title("TERUS DARIPADA\nPEMAJU",4.5,1.9,'yellow','navy',.55,T_CHK,T_TAG-.24)
title("HARGA\nTAPAK!",4.1,2.05,'orange','white',.92,T_TAG,None)
for x,y,s,d,t0 in ((-.8,.30,.5,-1,.3),(.8,.33,.42,-1,.4),(.62,.93,.36,-2,.5),(-.66,.9,.42,-2,.45)):
    o=obj(CLOUD,'cloud'); ui(o,x,y,d); pop(o,t0,.6,base=s); X=o.location.x
    ANIM.append(lambda t,o=o,X=X,q=t0: setattr(o.location,'x',X+.12*math.sin(t*.9+q*5)))
run()
