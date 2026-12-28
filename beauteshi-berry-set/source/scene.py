import bpy,sys,math,random,numpy as np,cv2,os
from mathutils import Vector,Matrix,Euler
W=os.path.dirname(os.path.abspath(__file__))
argv=sys.argv[1:]
FR=int(os.environ.get('FRAMES','264'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;col=sc.collection
random.seed(4);np.random.seed(4)
def mat(n,base=(.8,.8,.8),rough=.4,tex=None,alpha=False,coat=0,sss=0,sr=(.6,.1,.05),spec=.5,extra=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*base,1);b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.08
    b.inputs['Specular IOR Level'].default_value=spec
    if sss:
        b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=sr;b.inputs['Subsurface Scale'].default_value=.25
    if tex:
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(f'{W}/{tex}');i.interpolation='Cubic'
        t.links.new(i.outputs['Color'],b.inputs['Base Color'])
        if alpha:t.links.new(i.outputs['Alpha'],b.inputs['Alpha'])
    if extra: extra(t,b)
    return m
def srgb(h): 
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c)
def obj(n,v,f,mats,uv=None,fm=None,smooth=False):
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(x) for x in v],[],f);o=bpy.data.objects.new(n,me);col.objects.link(o)
    for m in mats:me.materials.append(m)
    if fm:
        for p,k in zip(me.polygons,fm):p.material_index=k
    if uv is not None:
        l=me.uv_layers.new()
        for p in me.polygons:
            for li,vi in zip(p.loop_indices,p.vertices):l.data[li].uv=uv[vi]
    if smooth:
        for p in me.polygons:p.use_smooth=True
    return o
# ---- packaging. The film wrap is a light clear coat; label pixels come straight from the photo.
def side(tex_side): return mat('side_'+tex_side,srgb(tex_side),.38,coat=.25)
def box(n,w,h,d,tex,sidecol):
    b=.05
    m1=mat(n,rough=.45,tex=tex,coat=.22);m2=side(sidecol)
    X,Z,Y=w/2,h,d
    v=[(-X,0,0),(X,0,0),(X,0,Z),(-X,0,Z),(-X,Y,0),(X,Y,0),(X,Y,Z),(-X,Y,Z)]
    f=[(0,1,2,3),(1,5,6,2),(5,4,7,6),(4,0,3,7),(3,2,6,7),(4,5,1,0)]
    o=obj(n,v,f,[m1,m2],fm=[0,1,1,1,1,1])
    l=o.data.uv_layers.new();uv=[(0,0),(1,0),(1,1),(0,1)]
    for p in o.data.polygons:
        for k,li in enumerate(p.loop_indices):l.data[li].uv=uv[k]
    md=o.modifiers.new('b','BEVEL');md.width=b;md.segments=3
    return o
lot=box('lotion',7.1,15.55,4.6,'T_lotion.png','E3A9B3')
ser=box('serum',5.0,16.5,4.2,'T_serum.png','D98F9C')
boo=box('booster',7.6,6.09,5.2,'T_booster.png','DDB0B8')
def place(o,x,y,z,rz,rx=0):
    o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(rx),4,'X')
STEP=5.9
place(lot,-6.4,1.1,STEP,7);place(ser,-.35,.2,STEP,-2);place(boo,4.9,-6.4,0,-9)
# jar
def lathe(n,prof,mt,seg=128):
    v=[];f=[]
    for r,z in prof:
        for k in range(seg):a=2*math.pi*k/seg;v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(seg):f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    return obj(n,v,f,[mt],smooth=True)
R=4.9
plastic=mat('plastic',srgb('ECE4E8'),.28,coat=.4)
body=mat('jarbody',srgb('E9B9C3'),.3,coat=.4)
lid=lathe('lid',[(R-.02,3.4),(R,3.45),(R,5.0),(R-.04,5.16),(R-.14,5.26),(R-.3,5.28),(R-.42,5.22),(0.001,5.22)],plastic)
bod=lathe('body',[(0.001,0),(R-.5,0),(R-.25,.08),(R-.15,.25),(R-.12,3.2),(R-.2,3.4)],body)
seg=128;rr=R-.42
v=[(0,0,5.232)]+[(rr*math.cos(2*math.pi*k/seg),rr*math.sin(2*math.pi*k/seg),5.232) for k in range(seg)]
uv=[(.497,.51)]+[(.497+.447*math.cos(2*math.pi*k/seg),.51+.462*math.sin(2*math.pi*k/seg)) for k in range(seg)]
lab=obj('label',v,[(0,1+k,1+(k+1)%seg) for k in range(seg)],[mat('lid',rough=.4,tex='T_lid.png',coat=.25)],uv=uv)
# stood on its rim, leaning back
J=Matrix.Translation((-5.2,-5.2,R*1.0+.15))@Matrix.Rotation(math.radians(7),4,'Z')@Matrix.Rotation(math.radians(74),4,'X')
low=min((J@Vector(q.co)).z for o in(lid,bod) for q in o.data.vertices);J=Matrix.Translation((0,0,-low))@J
for o in(lid,bod,lab):o.matrix_world=J@Matrix.Translation((0,0,-2.6))
low=min((o.matrix_world@q.co).z for o in(lid,bod) for q in o.data.vertices)
for o in(lid,bod,lab):o.matrix_world=Matrix.Translation((0,0,-low))@o.matrix_world
# soap pouch: puffy sheet cut to its real outline
P=cv2.imread(f'{W}/T_pouch.png',cv2.IMREAD_UNCHANGED);H_,W_=P.shape[:2];al=(P[...,3]>127).astype(np.uint8)
dt=cv2.distanceTransform(al,cv2.DIST_L2,5);dt=cv2.GaussianBlur(dt,(0,0),18)
pw=9.6;S=pw/780.;nx,ny=150,190
v=[];uv=[];f=[]
for j in range(ny+1):
    for i in range(nx+1):
        px=i/nx*(W_-1);py=j/ny*(H_-1);d=dt[int(py),int(px)]
        puff=1.75*(1-math.exp(-max(0,d-35)/95.))
        v.append(((px-480)*S,-puff,(1132-py)*S));uv.append((px/W_,1-py/H_))
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i;f.append((a,a+nx+1,a+nx+2,a+1))
def foil(t,b):
    b.inputs['Metallic'].default_value=0
pou=obj('pouch',v,f,[mat('pouch',rough=.36,tex='T_pouch.png',alpha=True,coat=.3)],uv=uv,smooth=True)
pou.matrix_world=Matrix.Translation((6.95,.9,STEP))@Matrix.Rotation(math.radians(-8),4,'Z')@Matrix.Rotation(math.radians(-9),4,'X')
# ---- set
pink=mat('table',srgb('F6C3CF'),.42,spec=.35)
wall=mat('wall',srgb('F7CBD5'),.9,spec=.1)
def cyc():
    pts=[(-60,0)]+[(22+9*math.sin(a),9-9*math.cos(a)) for a in np.linspace(0,math.pi/2,24)]+[(31,70)]
    v=[];f=[]
    for y,z in pts:v+=[(-70,y,z),(70,y,z)]
    for i in range(len(pts)-1):f.append((2*i,2*i+1,2*i+3,2*i+2))
    return obj('cyc',v,f,[pink],smooth=True)
cyc()
# rounded riser under the back row
def riser(cx,cy,w,d,h,r):
    v=[];n=16;pts=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for k in range(n+1):
            a=math.radians(a0+90*k/n);pts.append((cx+sx*(w/2-r)+r*math.cos(a),cy+sy*(d/2-r)+r*math.sin(a)))
    N=len(pts);v=[(*p,0) for p in pts]+[(*p,h) for p in pts]
    f=[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]+[tuple(range(N,2*N))]
    o=obj('riser',v,f,[mat('riser',srgb('F9D3DB'),.45,spec=.35)]);m=o.modifiers.new('b','BEVEL');m.width=.22;m.segments=5;m.limit_method='ANGLE'
    for p in o.data.polygons[:-1]:p.use_smooth=True
    return o
riser(.6,2.6,24.5,7.6,STEP,3.2)
# ---- strawberries
def berry_mesh(seed):
    rs=np.random.RandomState(seed);nu,nv=160,120
    L=3.0;Rm=1.28
    def prof(t): # t 0 top ..1 tip
        return Rm*(math.sin(math.pi*min(1,t*.5+.0)**.62)**.8 if False else (1-(1-min(t/.34,1))**2.4)**.55*(1-max(0,(t-.30)/.70)**1.9)**.62)
    lob=rs.uniform(-.05,.05,4);ph=rs.uniform(0,6.28,4)
    V=np.zeros((nv+1,nu,3))
    for j in range(nv+1):
        t=j/nv;r=prof(t);z=L*(1-t)-.0+(-.28*math.exp(-(t/.05)**2) if False else 0)
        for i in range(nu):
            a=2*math.pi*i/nu;q=r*(1+sum(lob[k]*math.cos((k+2)*a+ph[k]) for k in range(4))*(1-.4*t));V[j,i]=(q*math.cos(a),q*math.sin(a),z)
    # seed sites
    sites=[];rows=12
    for q in range(rows):
        t=.09+.84*q/(rows-1);r=prof(t);n=max(4,int(2*math.pi*r/.47))
        for k in range(n):
            a=2*math.pi*(k+.5*(q%2))/n+rs.uniform(-.08,.08);tt=t+rs.uniform(-.01,.01);r2=prof(tt)*(1+sum(lob[m]*math.cos((m+2)*a+ph[m]) for m in range(4))*(1-.4*tt))
            sites.append((r2*math.cos(a),r2*math.sin(a),L*(1-tt)))
    s=np.array(sites);P=V.reshape(-1,3)
    N=np.zeros_like(V);du=np.roll(V,-1,1)-np.roll(V,1,1);dv=np.gradient(V,axis=0);N=np.cross(dv,du);N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9
    N[0]=(0,0,1);N[-1]=(0,0,-1);N=N.reshape(-1,3)
    if (N*(P-[0,0,L*.55])).sum()<0:N=-N;N[:nu]=(0,0,1);N[-nu:]=(0,0,-1)
    D=np.sqrt(((P[:,None]-s[None])**2).sum(2));d=D.min(1)
    P2=P+N*(-.085*np.exp(-(d/.105)**2)+.028*np.exp(-((d-.2)/.09)**2))[:,None]
    f=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)]
    idx=D.argmin(0);return P2,f,s-N[idx]*.045,N[idx],L
def red_nodes(t,b):
    g=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');r=t.nodes.new('ShaderNodeValToRGB')
    mth=t.nodes.new('ShaderNodeMath');mth.operation='DIVIDE';mth.inputs[1].default_value=3.0
    t.links.new(g.outputs['Object'],s.inputs[0]);t.links.new(s.outputs['Z'],mth.inputs[0]);t.links.new(mth.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color'])
    e=r.color_ramp.elements;e[0].position=0;e[0].color=(.50,.006,.010,1);e[1].position=1;e[1].color=(.80,.22,.10,1)
    x=e.new(.72);x.color=(.62,.012,.014,1);x=e.new(.90);x.color=(.66,.03,.02,1)
RED=mat('berry',(.6,.01,.01),.24,coat=.35,sss=.25,sr=(1,.12,.06),extra=red_nodes)
SEED=mat('seed',srgb('E9B552'),.4,coat=.2)
GRN=mat('leaf',srgb('5E9A35'),.45,sss=.1,sr=(.2,.5,.1));GRN2=mat('stem',srgb('8DB458'),.5)
BM=[]
for sd in range(4):
    P2,f,sp,sn,L=berry_mesh(sd);V=[tuple(p) for p in P2];F=list(f);FM=[0]*len(F)
    # seeds
    for p,n in zip(sp,sn):
        n=Vector(n);dn=Vector((0,0,-1));tv=(dn-n*dn.dot(n));tv=tv.normalized() if tv.length>1e-3 else Vector((1,0,0));bv=n.cross(tv);b0=len(V);U,Q=8,5
        for j in range(Q+1):
            th=math.pi*j/Q
            for i in range(U):
                a=2*math.pi*i/U;c=tv*(math.cos(th)*.080)+bv*(math.sin(th)*math.cos(a)*.042)+n*(math.sin(th)*math.sin(a)*.036);V.append(tuple(Vector(p)+c))
        for j in range(Q):
            for i in range(U):F.append((b0+j*U+i,b0+j*U+(i+1)%U,b0+(j+1)*U+(i+1)%U,b0+(j+1)*U+i));FM.append(1)
    # calyx
    rs=np.random.RandomState(50+sd);nl=9
    for k in range(nl):
        a=2*math.pi*k/nl+rs.uniform(-.15,.15);ln=rs.uniform(1.15,1.55);wd=rs.uniform(.24,.32);cur=rs.uniform(.15,.75);b0=len(V);q=12
        for i in range(q+1):
            u=i/q;rad=.06+ln*u*.93;z=L+.05+.16*math.sin(u*2.2)-cur*.75*max(0,u-.35)**1.6+(.5*max(0,u-.6)**1.5 if k%3==0 else 0)
            z=max(z,L*(1-0)-.02-1.4*max(0,rad/1.28-.62)**2.0+.03) if k%3 else max(z,L-1.0*max(0,rad/1.28-.6)**2+.05)
            ww=wd*math.sin(math.pi*min(1,(u*.92+.08))**.75)
            for sgn in(-1,0,1):
                x=rad;y=sgn*ww;V.append((x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z+(.07 if sgn else 0)*ww/.3))
        for i in range(q):
            for c in(0,1):F.append((b0+3*i+c,b0+3*i+c+1,b0+3*i+c+4,b0+3*i+c+3));FM.append(2)
    b0=len(V);U=10;Q=10
    for j in range(Q+1):
        u=j/Q
        for i in range(U):
            a=2*math.pi*i/U;r=.085*(1-.25*u);V.append((r*math.cos(a)+.35*u*u,r*math.sin(a),L+.02+1.0*u))
    for j in range(Q):
        for i in range(U):F.append((b0+j*U+i,b0+j*U+(i+1)%U,b0+(j+1)*U+(i+1)%U,b0+(j+1)*U+i));FM.append(3)
    F.append(tuple(b0+Q*U+i for i in range(U)));FM.append(3)
    o=obj(f'berry{sd}',V,F,[RED,SEED,GRN,GRN2],fm=FM,smooth=True);BM.append(o.data);bpy.data.objects.remove(o)
def berry(i,x,y,z0,tilt,az,spin,s):
    o=bpy.data.objects.new('b',BM[i%4]);col.objects.link(o)
    M=Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Rotation(math.radians(tilt),4,'Y')@Matrix.Rotation(math.radians(spin),4,'Z')@Matrix.Scale(s,4)
    co=np.array([v.co for v in BM[i%4].vertices][:160*121]);z=(np.array(M.to_3x3())@co.T)[2].min()
    c=M@Vector((0,0,1.6*1));o.matrix_world=Matrix.Translation((x-c.x,y-c.y,z0-z))@M;return o
# (mesh, x, y, floor, tilt, azimuth, spin, scale)
for b in [(0,.05,-8.6,0,97,205,30,1.05),(1,2.75,-10.2,0,22,250,80,1.02),(2,-1.3,-11.6,0,96,160,200,1.0),(3,7.9,-11.0,0,98,20,140,1.06),(1,10.4,-8.0,0,96,75,10,.95),
          (0,-8.9,-9.3,0,98,215,300,1.08),(2,-5.6,-12.0,0,97,-20,60,.96),(3,-10.6,-5.6,0,95,120,90,.98),(2,.3,-5.2,0,18,40,70,1.02),
          (0,10.4,-3.6,0,97,40,250,1.0),(1,5.6,-14.0,0,97,190,20,1.0),(3,-9.0,-14.6,0,97,250,170,1.05),(0,1.0,-15.6,0,96,100,40,1.02),
          (3,-10.3,1.6,STEP,20,200,40,.92),(1,11.6,3.6,STEP,97,110,60,.9)]:
    berry(*b)
# ---- light
def area(n,loc,tgt,size,pw,c=(1,1,1),sy=None):
    l=bpy.data.lights.new(n,'AREA');l.energy=pw;l.color=c;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new(n,l);col.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
K=float(os.environ.get('LK','1'))
area('key',(-26,-24,36),(0,0,8),20,19000*K,(1,.965,.93))
area('fill',(30,-30,20),(0,0,8),26,4200*K,(1,.94,.96))
area('rim',(16,18,34),(0,0,12),14,7000*K,(1,.93,.94))
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');bg.inputs[0].default_value=(1,.88,.91,1);bg.inputs[1].default_value=.30
# ---- camera: slow push-in with a slight drift
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);col.objects.link(co);sc.camera=co
cam.lens=62;cam.sensor_fit='VERTICAL';cam.sensor_height=36
cam.dof.use_dof=True;cam.dof.aperture_fstop=float(os.environ.get('FSTOP','.55'))
def setcam(u):
    e=u*u*(3-2*u)*.35+u*.65   # nearly linear, soft ends
    D=90-16*e;az=math.radians(-5+6.5*e);el=math.radians(17-2.0*e);T=Vector((.35,-2.0,13.6-1.0*e))
    co.location=T+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*D
    co.rotation_euler=(T-co.location).to_track_quat('-Z','Y').to_euler();cam.dof.focus_distance=(Vector((0,-2.2,8))-co.location).length
r=sc.render;r.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('SPP','24'))
sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.045
sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=6;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=int(os.environ.get('PCT','100'))
if os.environ.get('EXR'):
    sc.view_layers[0].use_pass_position=True
    try:r.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception as e:print(e)
    r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='32';r.image_settings.exr_codec='ZIP'
else:r.image_settings.file_format='PNG'
sc.view_settings.view_transform=os.environ.get('VT','Standard')
sc.view_settings.exposure=float(os.environ.get('EXP','0'))
if __name__=='__main__':
    import time
    os.makedirs(argv[0],exist_ok=True)
    for a in argv[1:]:
        i=int(a)
        p=f'{argv[0]}/{i:04d}.'+('exr' if os.environ.get('EXR') else 'png')
        if os.path.exists(p):continue
        setcam(i/(FR-1));r.filepath=p;t=time.time();bpy.ops.render.render(write_still=True);np.save(f'{argv[0]}/{i:04d}.npy',np.array([list(q) for q in co.matrix_world]));print('frame',i,round(time.time()-t,1),flush=True)
