"""Shared 3D kit for the pemaju hartanah scenes: materials, terrace house, props, pop-up animation, 3D signs, lights, render.
usage of each scene file: python sceneN.py OUT_DIR START END [STEP] [SCALE%] [SAMPLES]"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix
OUT,F0,F1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
STEP=int(sys.argv[4]) if len(sys.argv)>4 else 1
SCALE=int(sys.argv[5]) if len(sys.argv)>5 else 100
SPP=int(sys.argv[6]) if len(sys.argv)>6 else 20
FPS=30; HERE=os.path.dirname(os.path.abspath(__file__))
FONT=os.path.join(HERE,"../kos-rumah-283k/fonts/Montserrat-900.ttf")
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; COL=S.collection; random.seed(4)

# ---------- materials ----------
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
MATS={}
def mat(name,hexc,rough=.55,emit=0,metal=0):
    m=bpy.data.materials.new(name)
    try: m.use_nodes=True
    except Exception: pass
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(hexc); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    if emit:
        b.inputs['Emission Color'].default_value=lin(hexc); b.inputs['Emission Strength'].default_value=emit
    MATS[name]=m; return m
for a in [('white','#FFFFFF',.4),('wall','#FBF6EC'),('greige','#B9ABA0'),('trim','#8E8A8C'),('cream','#F6E3BF'),
          ('roof','#8A6250',.75),('fascia','#EFE8E0'),('door','#4A2A22',.35),('frame','#20242A',.4),('glass','#2E7C93',.08),
          ('drive','#59616E',.7),('road','#4C5566',.8),('line','#FFFFFF'),('grass','#55BE3C',.95),('leaf','#35B25A',.7),
          ('leaf2','#7ED348',.7),('trunk','#9A6438',.8),('red','#FF4D4D',.25),('yellow','#FFBE0B',.5),('orange','#FF6A00',.6),
          ('navy','#04304F',.85),('tyre','#22252B',.7),('pave','#E3E6EA',.7),('ring','#19C3D6',.3),('cloud','#FFFFFF',.9),
          ('metal','#C9CED6',.3),('flower','#FF6FA8',.5)]: mat(*a)
mat('lamp','#FFF1B8',.4,2.0); mat('head','#FFF7D6',.3,.6)

# ---------- mesh builder ----------
class B:
    def __init__(s): s.bm=bmesh.new(); s.mats=[]
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _merge(s,t,m,smooth=False):
        i=s.mi(m)
        for f in t.faces: f.material_index=i; f.smooth=smooth
        me=bpy.data.meshes.new('t'); t.to_mesh(me); t.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def box(s,x0,x1,y0,y1,z0,z1,m,bev=.012,seg=2):
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1)
        for v in t.verts: v.co=Vector((x0+(v.co.x+.5)*(x1-x0),y0+(v.co.y+.5)*(y1-y0),z0+(v.co.z+.5)*(z1-z0)))
        if bev: bmesh.ops.bevel(t,geom=t.edges[:],offset=min(bev,.45*min(x1-x0,y1-y0,z1-z0)),segments=seg,affect='EDGES',profile=.5)
        s._merge(t,m)
    def prism(s,pts,axis,a,b,m):
        t=bmesh.new(); mk=(lambda p,q:(q,p[0],p[1])) if axis=='x' else (lambda p,q:(p[0],q,p[1])) if axis=='y' else (lambda p,q:(p[0],p[1],q))
        A=[t.verts.new(mk(p,a)) for p in pts]; C=[t.verts.new(mk(p,b)) for p in pts]; n=len(pts)
        t.faces.new(A); t.faces.new(C[::-1])
        for i in range(n): t.faces.new((A[i],C[i],C[(i+1)%n],A[(i+1)%n]))
        bmesh.ops.recalc_face_normals(t,faces=t.faces[:]); s._merge(t,m)
    def cyl(s,c,r0,r1,h,m,n=48,bev=0,rot=None):
        t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=n,radius1=r0,radius2=r1,depth=h)
        if bev:
            e=[e for e in t.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6 and len(e.link_faces)==2]
            bmesh.ops.bevel(t,geom=e,offset=bev,segments=4,affect='EDGES',profile=.5)
        if rot: bmesh.ops.transform(t,matrix=rot.to_4x4(),verts=t.verts)
        bmesh.ops.translate(t,vec=Vector(c),verts=t.verts); s._merge(t,m,n>12 and not bev)
    def ball(s,c,r,m,sc=(1,1,1),sub=3):
        t=bmesh.new(); bmesh.ops.create_icosphere(t,subdivisions=sub,radius=r)
        for v in t.verts: v.co=Vector((v.co.x*sc[0]+c[0],v.co.y*sc[1]+c[1],v.co.z*sc[2]+c[2]))
        s._merge(t,m,True)
    def tiles(s,o,u,v,nc,nr,m,amp=.016):
        """corrugated, stepped roof tiles: o origin, u along eave, v up the slope"""
        o,u,v=map(Vector,(o,u,v)); n=u.cross(v).normalized()
        if n.z<0: n=-n
        t=bmesh.new(); K=6
        for r in range(nr):
            rows=[]
            for q,lift in ((r/nr,.022),((r+1.02)/nr,.004)):
                rows.append([t.verts.new(o+u*(i/(nc*K))+v*min(q,1)+n*(lift+amp*(1+math.cos(2*math.pi*i/K))/2)) for i in range(nc*K+1)])
            base=[t.verts.new(o+u*(i/(nc*K))+v*(r/nr)) for i in range(nc*K+1)]
            for i in range(nc*K):
                t.faces.new((rows[0][i],rows[0][i+1],rows[1][i+1],rows[1][i])); t.faces.new((base[i],base[i+1],rows[0][i+1],rows[0][i]))
        bmesh.ops.recalc_face_normals(t,faces=t.faces[:]); s._merge(t,m)
    def mesh(s,name):
        me=bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(MATS[m])
        return me
def obj(me,name,loc=(0,0,0),rz=0,parent=None):
    o=bpy.data.objects.new(name,me); COL.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rz)
    if parent: o.parent=parent
    return o

# ---------- the house (one 2.0-wide unit, front faces -Y), modelled from the photo ----------
class HB(B):
    """builder for the stand-alone house: every part ending on the side plane x=+-1 sticks out a hair more than the last, so no faces coincide"""
    n=0
    def _x(s,x): return x+math.copysign(HB.n*.0005,x) if abs(abs(x)-1)<.002 else x
    def box(s,x0,x1,*a,**k): HB.n+=1; super().box(s._x(x0),s._x(x1),*a,**k)
    def prism(s,pts,axis,a,b,m):
        if axis=='x': HB.n+=1; a,b=s._x(a),s._x(b)
        super().prism(pts,axis,a,b,m)
def build_house(hero=False):
    W=1.0; EZ=1.2; YF=-1.32; YB=1.55; YR=.12; RZ=1.92
    b=HB() if hero else B() # yard, driveway, party walls, gate pillars
    b.box(-W,W,YF-.12,YB,0,.05,'pave',.01); b.box(-W+.09,W-.09,YF-.14,0,.03,.065,'drive',.006)
    for s in (-1,1):
        a=sorted((s*W,s*(W-.045))); b.box(*a,YF+(0 if hero else .05),(.03 if hero else 0),.04,.5,'wall')
        a=sorted((s*W,s*(W-.17))); b.box(*a,YF-.16,YF+.04,.04,.56,'cream',.01)
        for z in (.22,.385): 
            c=sorted((s*W*.999,s*(W-.174))); b.box(*c,YF-.164,YF+.044,z,z+.014,'trim',0)
        a=sorted((s*W,s*(W-.2))); b.box(*a,YF-.19,YF+.07,.555,.6,'trim')
    b.box(W-.13,W-.045,YF-.172,YF-.15,.45,.475,'metal',.004)
    YARD=b.mesh('yard')
    b=HB() if hero else B() # body
    b.box(-W,W,0,YB-.1,.04,EZ,'wall',.006)
    for x0,x1 in ((-.79,-.65),(-.56,-.42),(-.33,-.19),(.5,.7)):
        b.box(x0,x1,-.025,.02,.24,.93,'frame',.006); b.box(x0+.02,x1-.02,-.032,.0,.26,.36,'glass',0)
        b.box(x0+.02,x1-.02,-.032,0,.385,.74,'glass',0); b.box(x0+.02,x1-.02,-.032,0,.765,.91,'glass',0)
    b.box(-.09,.39,-.02,.02,.05,.82,'frame',.006); b.box(-.09,.39,-.12,0,.04,.085,'cream',.006)
    for x0 in (-.07,.155):
        b.box(x0,x0+.215,-.045,0,.08,.8,'door',.008)
        for z in (.14,.48): b.box(x0+.04,x0+.175,-.056,-.03,z,z+.26,'door',.008)
    b.ball((.135,-.06,.42),.016,'yellow',sub=2); b.ball((.175,-.06,.42),.016,'yellow',sub=2)
    b.box(-.165,-.11,-.03,0,.6,.67,'frame',.004)
    for s in (-1,1):
        a=sorted((s*W,s*(W-(.12 if hero else .075)))); b.box(*a,YF+.06,YF+.22,.04,EZ,'greige',.01)
    BODY=b.mesh('body')
    b=HB() if hero else B() # roof group
    b.box(-W,W,YF+.03,YF+.25,EZ-.13,EZ+.06,'greige',.008)
    for s in (-1,1):
        a=sorted((s*W,s*(W-.06))); b.box(*a,YF+.2,.02,EZ-.1,EZ+.02,'trim',.006)
    sl=lambda y:EZ+.06+(RZ-EZ-.06)*((y-(YF-.1))/(YR-(YF-.1)) if y<YR else ((YB+.08)-y)/((YB+.08)-YR))
    b.prism([(YF-.02,EZ),(YB,EZ),(YB,sl(YB)-.03),(YR,RZ-.03),(YF-.02,sl(YF-.02)-.03)],'x',-W,W,'wall')
    b.tiles((-W,YF-.1,EZ+.06),(2*W,0,0),(0,YR-YF+.1,RZ-EZ-.06),16,9,'roof'); b.tiles((-W,YB+.08,EZ+.06),(2*W,0,0),(0,YR-YB-.08,RZ-EZ-.06),16,9,'roof')
    b.box(-W,W,YF-.13,YF-.07,EZ-.01,EZ+.085,'fascia',.008)
    b.cyl((0,YR,RZ+.015),.045,.045,2*W,'roof',16,rot=Matrix.Rotation(math.pi/2,3,'Y'))
    G=.68; GZ=EZ+.62; yg=YF-.2 # front gable
    b.prism([(-G+.02,EZ+.02),(G-.02,EZ+.02),(0,GZ-.03)],'y',yg+.12,YR,'greige')
    for z,w in ((EZ+.1,.52),(EZ+.24,.36)): b.box(-w,w,yg+.105,yg+.13,z,z+.02,'trim',0)
    for s in (-1,1):
        b.tiles((s*(G+.06),yg,EZ+.03),(0,YR-yg,0),(-s*(G+.06),0,GZ-EZ),12,6,'roof')
        d=Vector((-s*(G+.08),0,GZ-EZ+.01)); n=Vector((0,0,-.12))
        p=Vector((s*(G+.08),0,EZ+.03)); q=p+d
        b.prism([(p.x,p.z),(q.x,q.z),(q.x,q.z-.13),(p.x,p.z-.1)],'y',yg-.03,yg+.05,'fascia')
    b.cyl((0,(yg+YR)/2,GZ+.05),.042,.042,YR-yg+.04,'roof',16,rot=Matrix.Rotation(math.pi/2,3,'X'))
    b.ball((0,yg-.01,GZ+.05),.05,'roof',sub=2)
    ROOF=b.mesh('roof')
    return YARD,BODY,ROOF
YARD,BODY,ROOF=build_house()

def clip_band(y0,y1,r):
    ys=[y0+(y1-y0)*i/24 for i in range(25)]
    return [(math.sqrt(r*r-y*y),y) for y in ys]+[(-math.sqrt(r*r-y*y),y) for y in ys[::-1]]
# ---------- props ----------
def tree(l,h=1):
    b=B(); b.cyl((0,0,.3*h),.06,.045,.6*h,'trunk',12)
    for x,y,z,r in ((0,0,.85,.36),(.2,.05,.7,.25),(-.2,-.05,.72,.26),(.02,-.15,.68,.24),(0,.02,1.12,.24)): b.ball((x,y,z*h),r*h,l)
    return b.mesh('tree')
T1,T2=tree('leaf',1.05),tree('leaf2',.85)
b=B()
for x,r in ((-.2,.14),(0,.18),(.2,.14)): b.ball((x,0,.1),r,'leaf')
for x,y,z in ((-.2,-.12,.17),(.03,-.15,.2),(.2,-.1,.19),(-.07,-.12,.25)): b.ball((x,y,z),.035,'flower',sub=2)
BUSH=b.mesh('bush')
b=B(); b.cyl((0,0,.7),.03,.022,1.4,'metal',12); b.box(-.02,.02,-.36,0,1.37,1.41,'metal',.008); b.box(-.05,.05,-.42,-.22,1.34,1.38,'lamp',.012)
LAMP=b.mesh('lamp')
def car(c):
    b=B(); b.box(-.52,.52,-.23,.23,.1,.31,c,.07,4); b.box(-.3,.26,-.2,.2,.27,.5,'glass',.07,4); b.box(-.25,.21,-.19,.19,.46,.52,c,.03,3)
    for x in (-.32,.32):
        for y in (-.21,.21): b.cyl((x,y,.11),.11,.11,.08,'tyre',24,rot=Matrix.Rotation(math.pi/2,3,'X')); b.cyl((x,y*1.12,.11),.05,.05,.05,'metal',16,rot=Matrix.Rotation(math.pi/2,3,'X'))
    for y in (-.15,.15): b.box(.5,.53,y-.045,y+.045,.2,.26,'head',.01)
    return b.mesh('car')
CR,CY=car('red'),car('yellow')
b=B()
for x,y,z,r in ((0,0,0,.42),(.42,.05,-.08,.3),(-.42,0,-.08,.31),(.18,-.1,.18,.28),(-.2,-.05,.16,.27),(.7,0,-.17,.17),(-.7,0,-.17,.17)): b.ball((x,y,z),r,'cloud')
CLOUD=b.mesh('cloud')
b=B(); b.ball((0,0,.62),.3,'orange',sub=4); b.cyl((0,0,.27),.02,.255,.5,'orange',48); b.cyl((0,-.27,.63),.15,.15,.09,'white',40,rot=Matrix.Rotation(math.pi/2,3,'X'))
PIN=b.mesh('pin')

# ---------- animation helpers ----------
def cl(x): return max(0.,min(1.,x))
def back(t,k=1.9): t=cl(t)-1; return t*t*((k+1)*t+k)+1
def out(t): return 1-(1-cl(t))**3
def ease(t): t=cl(t); return t*t*(3-2*t)
ANIM=[]
def pop(o,t0,d=.55,out_t=None,base=1,axis=None):
    def f(t):
        s=back((t-t0)/d) if t>t0 else 0
        if out_t and t>out_t: s=1-ease((t-out_t)/.22)
        s=max(s,0)*base; o.hide_render=s<.004
        if not o.hide_render: o.scale=(1,1,s) if axis=='z' else (s,s,s)
    ANIM.append(f)
def house(x,y,t0):
    a=obj(YARD,'yard',(x,y,.05)); c=obj(BODY,'body',(x,y,.05)); r=obj(ROOF,'roof',(x,y,.05))
    pop(a,t0,.4); pop(c,t0+.14,.5,axis='z')
    def f(t):
        q=(t-t0-.36)/.55; r.hide_render=q<=0
        if q>0:
            e=back(q,1.4); r.location.z=.05+(1-e)*1.5; k=.35+.65*out(q*1.7); r.scale=(k,k,k)
    ANIM.append(f)

CAM_YAW=[0]
# ---------- camera, camera-facing clouds + 3D titles ----------
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); COL.objects.link(cam); S.camera=cam
cam.data.lens=70; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.clip_end=300
rig=bpy.data.objects.new('rig',None); COL.objects.link(rig); rig.parent=cam
DIST=30.0; HALF_H=DIST*18/70; HALF_W=HALF_H*9/16   # frame half-size at the title plane
TD=20.0; k=TD/DIST; 
def ui(o,x,y,d=0): o.parent=rig; o.location=(x*HALF_W*k,y*HALF_H*k,-TD+d); o.visible_shadow=False
font=bpy.data.fonts.load(FONT)
def text(body,size,m,parent,loc,ext=.05):
    c=bpy.data.curves.new('txt','FONT'); c.body=body; c.font=font; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'
    c.extrude=ext; c.bevel_depth=.012; c.bevel_resolution=2; c.space_line=.85; c.space_character=1.06; c.materials.append(MATS[m])
    o=bpy.data.objects.new('txt',c); COL.objects.link(o); o.parent=parent; o.location=loc; o.visible_shadow=True; return o
def card(w,h,r,m,tail=False,rim=None):
    pts=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        pts+=[(cx+r*math.cos(math.radians(a0+a)),cy+r*math.sin(math.radians(a0+a))) for a in range(0,91,6)]
        if tail and a0==180: pts+=[(-w*.16,-h/2),(-w*.2,-h/2-.42),(-w*.02,-h/2)]
    c=bpy.data.curves.new('card','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=.1; c.bevel_depth=.05; c.bevel_resolution=4
    sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,(x,y) in enumerate(pts): sp.points[i].co=(x,y,0,1)
    sp.use_cyclic_u=True; c.materials.append(MATS[m]); o=bpy.data.objects.new('card',c); COL.objects.link(o); return o
Y=.56
def title(body,w,h,cm,tm,size,t0,t1,tail=False):
    o=card(w,h,min(.42,h/2-.01),cm,tail); ui(o,0,Y); tx=text(body,size,tm,o,(0,-.02,.2)); pop(o,t0,.5,t1)
    g=ANIM[-1]
    def f(t): g(t); tx.hide_render=o.hide_render; o.rotation_euler=(math.radians(-6),math.radians(7*math.sin((t-t0)*1.7)),math.radians(-2+2*math.sin((t-t0)*2.1)))
    ANIM[-1]=f
# ---------- extruded shapes ----------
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
star=[(.5*q*math.cos(math.pi*i/4),.5*q*math.sin(math.pi*i/4)) for i in range(8) for q in ((1 if i%2==0 else .28),)]
# ---------- reusable infographic pieces ----------
def build_key():
    b=B(); torus(b,(0,.55,0),.38,.115,'gold'); b.cyl((0,-.4,0),.085,.085,1.15,'gold',32,rot=RX)
    b.cyl((0,.1,0),.15,.15,.09,'gold',32,rot=RX); b.cyl((0,-.02,0),.125,.125,.06,'gold',32,rot=RX); b.ball((0,-.97,0),.085,'gold')
    for y0,w in ((-.62,.3),(-.79,.22),(-.95,.33)): b.box(.03,.03+w,y0,y0+.115,-.055,.055,'gold',.02)
    b.prism([(-.13,.4),(.13,.4),(.13,.57),(.19,.57),(0,.75),(-.19,.57),(-.13,.57)],'z',-.05,.05,'gold')
    return obj(b.mesh('key'),'key')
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
def label(txt,par,loc,size,m='navy',w=None,cardm='white',h=.62):   # standing name plate facing the viewer
    c=card(w,h,.2,cardm); c.data.extrude=.05; c.data.bevel_depth=.03; c.parent=par; c.location=loc; c.rotation_euler=(math.pi/2-.12,0,0); tx=text(txt,size,m,c,(0,-.01,.1),.03); tx.data.bevel_depth=.005; return [c,tx]
def burst(x,y,t0,n,cols=('yellow','white')):
    for i in range(n):
        a=2*math.pi*(i+.3)/n; o=shape(star,cols[i%2],.02,.012); ui(o,x,y,.3); o0=o.location.copy(); sz=random.uniform(.22,.36)
        def f(t,o=o,o0=o0,a=a,sz=sz):
            q=(t-t0)/.75; o.hide_render=not 0<q<1
            if 0<q<1: d=.45+.8*out(q); s=sz*math.sin(math.pi*q)+.001; o.scale=(s,)*3; o.location=(o0.x+d*math.cos(a),o0.y+d*math.sin(a),o0.z); o.rotation_euler.z=q*2
        ANIM.append(f)
def clouds():
    for x,y,s,d,t0 in ((-.8,.30,.5,-1,.3),(.8,.33,.42,-1,.4),(.62,.93,.36,-2,.5),(-.66,.9,.42,-2,.45)):
        o=obj(CLOUD,'cloud'); ui(o,x,y,d); pop(o,t0,.6,base=s); X=o.location.x
        ANIM.append(lambda t,o=o,X=X,q=t0: setattr(o.location,'x',X+.12*math.sin(t*.9+q*5)))
# ---------- light + render ----------
def area(loc,size,power,col,tgt=(0,0,0)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=power; l.color=col; o=bpy.data.objects.new('a',l); COL.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sun=bpy.data.lights.new('sun','SUN'); sun.energy=2.7; sun.angle=math.radians(9); sun.color=(1,.95,.86)
so=bpy.data.objects.new('sun',sun); COL.objects.link(so); so.rotation_euler=(Vector((0,0,0))-Vector((-6,-11,8.5))).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); S.world=w
try: w.use_nodes=True
except Exception: pass
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.72,.93,1,1); bg.inputs[1].default_value=.7
area((3,-22,5),12,1500,(1,.97,.92),(0,0,1))
S.render.engine='CYCLES'; C=S.cycles; C.samples=SPP; C.use_adaptive_sampling=True; C.adaptive_threshold=.03; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_quality='BALANCED'; C.denoising_prefilter='FAST'
C.max_bounces=5; C.diffuse_bounces=3; C.glossy_bounces=2; C.transmission_bounces=0; C.caustics_reflective=False; C.sample_clamp_indirect=4
S.render.use_persistent_data=True; S.render.film_transparent=True
S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=1080,1920,SCALE
S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=-.12
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.compression=20
def soft_fill():
    """push the front fill light far back so it lights camera-facing signs and the set evenly"""
    for l in [o for o in COL.objects if o.type=='LIGHT' and o.data.type=='AREA']:
        l.location=(8,-62,14); l.data.size=33; l.data.energy=7500; l.rotation_euler=(-Vector(l.location)).to_track_quat('-Z','Y').to_euler()
def run():
    os.makedirs(OUT,exist_ok=True)
    for f in range(F0,F1,STEP):
        p=os.path.join(OUT,f"{f:04d}.png")
        if os.path.exists(p): continue
        for a in ANIM: a(f/FPS)
        S.render.filepath=p; bpy.ops.render.render(write_still=True)
