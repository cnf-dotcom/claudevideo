"""JUBIMAS - "Rumah baru pertama anda": bandar miniatur isometrik (Blender / Cycles).

    python3 scene.py <v|h> <out_dir> [--frames a-b|a,b,c] [--scale 0.667] [--spp 16] [--save file.blend]

v = 9:16, h = 16:9.  20 s @ 30 fps.
"""
import bpy, bmesh, math, os, random, time, types, argparse, warnings
from mathutils import Vector, Matrix
warnings.filterwarnings('ignore', category=DeprecationWarning)

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'kos-rumah-283k')
ap = argparse.ArgumentParser()
ap.add_argument('fmt', choices=['v', 'h']); ap.add_argument('out')
ap.add_argument('--frames'); ap.add_argument('--scale', type=float, default=1.0)
ap.add_argument('--spp', type=int, default=16); ap.add_argument('--save')
A = ap.parse_args()

FPS, N = 30, 600
CUT = [2.2, 5.0, 7.8, 10.6, 13.4, 17.6]          # masa mula langkah 1..5, kemudian penutup

# ------------------------------------------------------------------ easing
def cl(x): return max(0.0, min(1.0, x))
def lin(t, a, b): return cl((t - a) / (b - a))
def io(x): x = cl(x); return 4*x**3 if x < .5 else 1 - (-2*x + 2)**3/2
def out3(x): return 1 - (1 - cl(x))**3
def back(x, s=1.5): x = cl(x) - 1; return 1 + (s + 1)*x**3 + s*x**2
def lerp(a, b, k): return a + (b - a)*k

# ------------------------------------------------------------------ setup
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
COL = S.collection
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
R = random.Random(11)

def hexlin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
MATS = {}
def mat(name, hx, rough=.6, metal=0, emit=0, spec=.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = hexlin(hx)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = hexlin(hx)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m
for a in [('ivory','F6F1E8',.55), ('white','FFFFFF',.5), ('stone','E4DCCF',.7), ('pave','EDE3D2',.8),
          ('road','B9B4AE',.8), ('dash','F5F3EE',.7), ('grass','8DAE6C',.95), ('leaf1','4F8A4C',.9),
          ('leaf2','7BA352',.9), ('leaf3','2F6B4C',.9), ('trunk','8A6544',.8),
          ('navy','141E7E',.45), ('deep','0C1246',.5), ('roof','1F2742',.7), ('wood','B9824F',.55),
          ('green','18A058',.35), ('ink','8790AE',.6), ('skin','E2B48C',.6), ('black','1B1E2B',.5),
          ('sand','DCCBAE',.8)]:
    mat(*a, spec=.12 if a[0] in ('navy', 'roof', 'deep') else .3)
mat('glass', '22408C', .08, 0, 0, .8); mat('glass2', '4C7FB4', .08, 0, 0, .8)
mat('water', '4FA9C9', .05, 0, 0, .8)
mat('gold', 'F0B53A', .3, .55); mat('goldm', 'F0B840', .45, .1)
mat('path', 'F2B93B', .4, .1, .35)
mat('glow', 'FFD48A', .4, 0, 0)
mat('paper', 'FDFCF9', .7); mat('screen', 'BFE3D2', .3)

# ------------------------------------------------------------------ mesh builder
class MB:
    def __init__(s): s.bm = bmesh.new(); s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _tag(s, vs, m, smooth=False):
        i = s.mi(m)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = i; f.smooth = smooth
    def box(s, x, y, z, w, d, h, m, rz=0):
        """x,y pusat; z dasar."""
        M = Matrix.Translation((x, y, z+h/2)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Diagonal((w, d, h, 1))
        s._tag(bmesh.ops.create_cube(s.bm, size=1, matrix=M)['verts'], m); return s
    def cyl(s, x, y, z, r, h, m, r2=None, seg=20, M=None):
        T = (M or Matrix()) @ Matrix.Translation((x, y, z+h/2))
        v = bmesh.ops.create_cone(s.bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, matrix=T)['verts']
        s._tag(v, m, seg > 8)
        for f in {f for q in v for f in q.link_faces}:
            if len(f.verts) > 4: f.smooth = False
        return s
    def ball(s, x, y, z, r, m, sz=1, sub=2):
        M = Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1, 1, sz, 1))
        s._tag(bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=r, matrix=M)['verts'], m, True); return s
    def gable(s, x, y, z, w, d, h, m, over=.12, axis='x', wall='ivory'):
        """bumbung dua belah; rabung selari axis."""
        def P(a, b, c): return (x+a, y+b, z+c) if axis == 'x' else (x-b, y+a, z+c)
        L, W = (w, d) if axis == 'x' else (d, w)
        a, b, t = L/2+over, W/2+over, .1
        k = over*h/(W/2)
        lo = [P(-a, -b, -k), P(a, -b, -k), P(a, 0, h), P(-a, 0, h), P(a, b, -k), P(-a, b, -k)]
        vs = [s.bm.verts.new(p) for p in lo] + [s.bm.verts.new((p[0], p[1], p[2]+t)) for p in lo]
        i = s.mi(m)
        for q in [(0,3,2,1),(3,5,4,2),(6,7,8,9),(9,8,10,11),(0,1,7,6),(4,5,11,10),(1,2,8,7),(2,4,10,8),(3,0,6,9),(5,3,9,11)]:
            f = s.bm.faces.new([vs[j] for j in q]); f.material_index = i
        g = [P(-L/2, -W/2, 0), P(-L/2, W/2, 0), P(-L/2, 0, h), P(L/2, -W/2, 0), P(L/2, W/2, 0), P(L/2, 0, h)]
        vs = [s.bm.verts.new(p) for p in g]; i = s.mi(wall)
        for q in [(0, 2, 1), (3, 4, 5)]: s.bm.faces.new([vs[j] for j in q]).material_index = i
        return s
    def poly(s, pts, z, h, m):
        """prisma daripada poligon xy."""
        lo = [s.bm.verts.new((p[0], p[1], z)) for p in pts]; hi = [s.bm.verts.new((p[0], p[1], z+h)) for p in pts]
        i = s.mi(m); n = len(pts); F = [s.bm.faces.new(lo[::-1]), s.bm.faces.new(hi)]
        F += [s.bm.faces.new((lo[k], lo[(k+1) % n], hi[(k+1) % n], hi[k])) for k in range(n)]
        for f in F: f.material_index = i
        return s
    def tree(s, x, y, z=0, k=1.0, m='leaf1'):
        s.cyl(x, y, z, .035*k, .35*k, 'trunk', seg=6); s.ball(x, y, z+.55*k, .29*k, m, 1.15); return s
    def cypress(s, x, y, z=0, k=1.0, m='leaf3'):
        s.cyl(x, y, z, .03*k, .2*k, 'trunk', seg=6); s.ball(x, y, z+.62*k, .19*k, m, 2.6); return s
    def mesh(s, name='m'):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(MATS[m])
        return me
    def obj(s, name='o', loc=(0, 0, 0), parent=None, bevel=0, rot=(0, 0, 0)):
        return place(s.mesh(name), name, loc, parent, bevel, rot)

def place(me, name='o', loc=(0, 0, 0), parent=None, bevel=0, rot=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    if parent: o.parent = parent
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
        b.angle_limit = math.radians(50); b.harden_normals = False
    return o
def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)): return place(None, name, loc, parent, 0, rot)
FONT = {}
def text(s, size, m, loc, parent=None, rot=(math.pi/2, 0, 0), ext=.03, w=800, fam='Montserrat', align='CENTER'):
    p = os.path.join(ASSETS, 'fonts', f'{fam}-{w}.ttf')
    if p not in FONT: FONT[p] = bpy.data.fonts.load(p)
    c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.font = FONT[p]; c.size = size; c.extrude = ext
    c.align_x = align; c.align_y = 'CENTER'; c.materials.append(MATS[m]); c.resolution_u = 6
    return place(c, 'T_'+s, loc, parent, 0, rot)
def tick(size, m, loc, parent=None, thick=.09, dep=.05, rot=(math.pi/2, 0, 0)):
    c = bpy.data.curves.new('tick', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = dep
    a = Vector((-.42, .02)); b = Vector((-.12, -.3)); d = Vector((.45, .34)); t = thick/size
    q = t/2*1.414
    pts = [a+Vector((0, q)), b+Vector((0, q)), d+Vector((0, q)), d+Vector((q, 0)), b+Vector((0, -q)), a+Vector((-q, 0))]
    sp = c.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u = True
    for i, p in enumerate(pts): sp.points[i].co = (p.x*size, p.y*size, 0, 1)
    c.materials.append(MATS[m]); return place(c, 'tick', loc, parent, 0, rot)
def image_mat(path):
    m = bpy.data.materials.new('logo'); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .5
    MATS['logo'] = m
image_mat(os.path.join(ASSETS, 'assets', 'jubimas_logo.png'))
def logo(w, loc, parent=None, rot=(math.pi/2, 0, 0)):
    h = w*364/538; me = bpy.data.meshes.new('logo')
    me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
    me.materials.append(MATS['logo']); return place(me, 'logo', loc, parent, 0, rot)

ANIM = []       # (obj, fn(t)->None, [data paths])
K = 1.0         # kelajuan animasi stesen semasa, relatif kepada T
T = 0.0
def anim(o, fn, *paths, raw=False):
    # beku nilai global semasa (T, x, y ...) supaya setiap stesen guna masanya sendiri
    if fn.__closure__ is None: fn = types.FunctionType(fn.__code__, dict(globals()), fn.__name__, fn.__defaults__)
    if not raw and K != 1:
        def g(t, fn=fn, T=T, K=K): fn(T+(t-T)*K)
        ANIM.append((o, g, paths))
    else: ANIM.append((o, fn, paths))
def pop(o, t0, d=.4, s=1.6, axis='xyz', base=1.0):
    def f(t, o=o):
        k = max(1e-3, back(lin(t, t0, t0+d), s))
        o.scale = tuple(base*(k if a in axis or k <= 1e-3 else 1) for a in 'xyz')
    anim(o, f, 'scale')

# ------------------------------------------------------------------ kota
P = 8.0; B = 6.0           # jarak blok, saiz blok
ST = [(0, 0), (0, 2), (-2, 2), (-2, 4), (-4, 4)]
STC = [Vector((i*P, j*P, 0)) for i, j in ST]

def pad(m='pave', g=None):
    b = MB().box(0, 0, 0, B, B, .14, 'pave')
    if g: b.box(0, 0, .14, B-.7, B-.7, .03, g)
    return b
Z = .14
def tower(b, x, y, w, d, n, fh=.42, slab='ivory', gl='glass', z=Z, fins=False, top=True):
    b.box(x, y, z, w-.24, d-.24, n*fh, gl)
    for k in range(n+1): b.box(x, y, z+k*fh-.03, w, d, .1, slab)
    if fins:
        for i in range(7):
            u = -w/2+.05+(w-.1)*i/6; v = -d/2+.05+(d-.1)*i/6
            for sy in (-1, 1): b.box(x+u, y+sy*(d/2+.02), z, .07, .1, n*fh, slab)
            for sx in (-1, 1): b.box(x+sx*(w/2+.02), y+v, z, .1, .07, n*fh, slab)
    if top:
        zt = z+n*fh+.07
        b.box(x+w*.16, y+d*.16, zt, w*.45, d*.45, .3, 'stone'); b.box(x-w*.25, y-d*.2, zt, w*.3, d*.4, .06, 'grass')
        b.ball(x-w*.25, y-d*.2, zt+.18, .16, 'leaf1')
    return b
def edge_trees(b, n=6, seed=0, side=2.72):
    r = random.Random(seed)
    for k in range(n):
        u = -2.4+4.8*k/(n-1)
        for x, y in ((u, -side), (side, u)):
            if r.random() < .8: b.tree(x, y, Z, r.uniform(.75, 1.05), r.choice(['leaf1', 'leaf2', 'leaf3']))
    return b
def house_small(b, x, y, k=1.0, roof='roof', acc='wood', rot=0):
    w = 1.5*k
    b.box(x, y, Z, w, 1.7*k, .62*k, 'ivory'); b.box(x-.12*k, y+.1*k, Z+.62*k, 1.2*k, 1.4*k, .55*k, 'white')
    b.box(x+.3*k, y-.86*k, Z, .6*k, .06, .46*k, acc); b.box(x-.38*k, y-.86*k, Z+.08, .4*k, .05, .36*k, 'glass')
    b.box(x-.12*k, y-.61*k, Z+.72*k, .7*k, .05, .32*k, 'glass'); b.box(x+w/2, y+.2*k, Z+.16*k, .05, .7*k, .3*k, 'glass')
    b.box(x+.49*k, y+.1*k, Z+.74*k, .05, .7*k, .3*k, 'glass')
    b.gable(x-.12*k, y+.1*k, Z+1.17*k, 1.2*k, 1.4*k, .42*k, roof, axis='x'); return b

LOW, TALL = [], []
def reg(l, b, n): l.append(b.mesh(n))
b = pad(g='grass')
for x in (-1.75, 0, 1.75): house_small(b, x, .9)
b.box(0, -1.55, Z, 5.2, .5, .035, 'stone'); edge_trees(b, 7, 1); reg(LOW, b, 'teres')
b = pad(g='grass')
house_small(b, -1.4, .9, 1.25, 'navy'); house_small(b, 1.45, 1.0, 1.25, 'roof'); b.box(1.2, -1.6, Z, 1.7, .9, .05, 'white'); b.box(1.2, -1.6, Z+.03, 1.5, .7, .035, 'water')
edge_trees(b, 6, 2); reg(LOW, b, 'banglo')
b = pad(g='grass'); b.cyl(-.3, .2, Z, 1.55, .06, 'sand', seg=40).cyl(-.3, .2, Z+.03, 1.35, .045, 'water', seg=40)
r = random.Random(5)
for k in range(17):
    a = k*2.399; q = 1.9+.55*r.random(); x, y = -.3+q*math.cos(a), .2+q*math.sin(a)
    (b.tree if k % 4 else b.cypress)(x, y, Z, r.uniform(.9, 1.35), r.choice(['leaf1', 'leaf2', 'leaf3']))
reg(LOW, b, 'taman')
b = pad(g='grass'); b.box(0, 0, Z+.03, .55, 5.3, .02, 'sand').box(0, 0, Z+.03, 5.3, .55, .021, 'sand').cyl(0, 0, Z, .8, .07, 'stone', seg=32).cyl(0, 0, Z+.07, .55, .02, 'water', seg=32).cyl(0, 0, Z, .1, .4, 'white')
for sx in (-1, 1):
    for sy in (-1, 1):
        for q in ((.9, .9), (1.9, .9), (.9, 1.9), (1.9, 1.9)): b.tree(sx*q[0], sy*q[1], Z, r.uniform(.9, 1.3), r.choice(['leaf1', 'leaf2', 'leaf3']))
reg(LOW, b, 'dataran')
b = pad(); tower(b, -.4, .6, 4.2, 2.4, 3, .5, gl='glass2'); b.box(-.4, -.75, Z+.42, 4.2, .5, .06, 'navy')
edge_trees(b, 6, 7); reg(LOW, b, 'kedai')
b = pad(g='grass')
for x in (-1.75, 0, 1.75): house_small(b, x, 1.2, 1, 'navy', 'goldm')
for x in (-1.75, 0, 1.75): b.box(x+.3, -.6, Z+.02, .55, 1.9, .03, 'stone')
edge_trees(b, 6, 12); reg(LOW, b, 'teres2')

b = pad(); tower(b, 0, .1, 3.3, 3.3, 15); edge_trees(b, 6, 3); reg(TALL, b, 't1')
b = pad(); tower(b, 0, .1, 4.4, 4.2, 3, .5, 'stone', top=False); tower(b, -.2, .3, 2.7, 2.9, 14, z=Z+1.55, fins=True); edge_trees(b, 6, 4); reg(TALL, b, 't2')
b = pad(g='grass'); tower(b, -1.2, .7, 2.0, 3.0, 13, gl='glass2'); tower(b, 1.3, .2, 2.0, 3.0, 9, slab='white'); edge_trees(b, 6, 5); reg(TALL, b, 't3')
b = pad(); tower(b, 0, .8, 4.6, 2.0, 8, gl='glass2'); tower(b, -1.3, -.8, 2.0, 1.9, 5); edge_trees(b, 6, 6); reg(TALL, b, 't4')
b = pad(); tower(b, 0, .2, 2.9, 2.9, 19, .4, 'white', fins=True, top=False); b.box(0, .2, Z+7.65, 2.2, 2.2, .35, 'goldm').box(0, .2, Z+8, 1.2, 1.2, .4, 'white'); edge_trees(b, 6, 8); reg(TALL, b, 't5')

el = math.radians(35.264)
def scr(v): return ((v[0]+v[1])/math.sqrt(2), (v[1]-v[0])/math.sqrt(2)*math.sin(el) + v[2]*math.cos(el))
prev = {}
for i in range(-15, 11):
    for j in range(-9, 15):
        if (i, j) in ST: continue
        c = (i*P, j*P, 0); sx, sy = scr(c)
        if not (-24 < sx < 46 and -28 < sy < 62): continue
        low = False
        for s in STC:
            x, y = scr(s); dy = y - sy
            if abs(sx-x) < 5 and -5 < dy < 13: low = True
            if abs(sx-x) < 7.5 and .5 < dy < 13: low = True     # depan stesen: jangan terlindung
        L = LOW if low or R.random() < .25 else TALL
        ch = [m for m in L if m not in (prev.get((i-1, j)), prev.get((i, j-1)))]
        me = R.choice(ch); prev[(i, j)] = me
        zs = R.uniform(.7, 1.12) if L is TALL else 1
        o = place(me, f'blk{i}_{j}', c, scale=(1, 1, zs))
        d = math.hypot(sx - scr(STC[0])[0], (sy - scr(STC[0])[1])*.8)
        if d < 34:
            t0 = -.6 + d*.042
            anim(o, lambda t, o=o, t0=t0, zs=zs: setattr(o, 'scale', (1, 1, zs*max(.02, back(lin(t, t0, t0+.9), 1.1)))), 'scale')
# jalan
MB().box(-16, 16, -.2, 420, 420, .2, 'road').obj('tanah')
b = MB()
for k in range(-16, 12):
    for q in range(-64, 100):
        x = k*P+4
        if abs(q*1.0 % 8 - 4) > 1.3: b.box(x, q*1.0, 0, .05, .5, .012, 'dash')
for k in range(-10, 16):
    for q in range(-120, 60):
        y = k*P+4
        if abs(q*1.0 % 8 - 4) > 1.3: b.box(q*1.0, y, 0, .5, .05, .012, 'dash')
b.obj('garisan')

# ------------------------------------------------------------------ laluan emas + kereta
RT = [Vector(p) for p in [(4, -26), (4, -4), (4, 12), (-12, 12), (-12, 28), (-33.4, 28), (-33.4, 29.75)]]
SEG = [(RT[i+1]-RT[i]).length for i in range(len(RT)-1)]
CUM = [sum(SEG[:i]) for i in range(len(SEG)+1)]
STOP = [(-.5, 5), (CUT[0], CUM[1]-.2), (CUT[1], CUM[2]-.2), (CUT[2], CUM[3]-.2), (CUT[3], CUM[4]-.2), (CUT[4], CUM[5]-8), (CUT[4]+2.2, CUM[6])]
MOVE = 1.15
def car_s(t):
    s = STOP[0][1]
    for k in range(1, len(STOP)):
        tc, d = STOP[k]; a, e = (-.4, 2.3) if k == 1 else (tc-MOVE/2, tc+MOVE/2+.1)
        s += (d-STOP[k-1][1])*io(lin(t, a, e))
    return s
def on_route(s):
    r = .75
    for i in range(len(SEG)):
        if s <= CUM[i+1] or i == len(SEG)-1:
            return RT[i] + (RT[i+1]-RT[i])*min(1, (s-CUM[i])/SEG[i])
def car_pose(s):
    a, b = on_route(max(0, s-.45)), on_route(min(CUM[-1], s+.45))
    if s > CUM[-1]-.5: a, b = on_route(CUM[-1]-.8), on_route(CUM[-1])
    p = on_route(s) if s > CUM[-1]-.5 else (a+b)/2
    d = b-a; return p, math.atan2(d.y, d.x)
for i in range(len(SEG)-1):
    d = (RT[i+1]-RT[i]).normalized()
    o = MB().box(.5, 0, 0, 1, .34, .035, 'path').obj(f'laluan{i}', (*RT[i], .012), rot=(0, 0, math.atan2(d.y, d.x)))
    c = MB().cyl(0, 0, 0, .17, .036, 'path', seg=24).obj(f'sendi{i}', (*RT[i], .012))
    def f(t, o=o, i=i): o.scale = (max(.001, min(SEG[i], car_s(t)-CUM[i])), 1, 1)
    def g(t, c=c, i=i): c.scale = (1, 1, 1) if car_s(t) >= CUM[i] else (.001,)*3
    anim(o, f, 'scale'); anim(c, g, 'scale')
car = empty('kereta')
b = MB().box(0, 0, .14, 1.35, .66, .24, 'navy').box(-.08, 0, .36, .74, .56, .24, 'glass').box(-.08, 0, .58, .62, .54, .04, 'navy')
b.box(.68, .2, .24, .02, .12, .07, 'white').box(.68, -.2, .24, .02, .12, .07, 'white').box(-.68, 0, .26, .02, .5, .05, 'goldm')
b.obj('badan', parent=car, bevel=.06)
b = MB()
for x in (-.42, .42):
    for y in (-.32, .32): b.cyl(0, 0, -.05, .15, .1, 'black', seg=20, M=Matrix.Translation((x, y, .15)) @ Matrix.Rotation(math.pi/2, 4, 'X'))
b.obj('tayar', parent=car)
def f(t):
    p, a = car_pose(car_s(t)); car.location = (p.x, p.y, .04 if p.y < 28.05 else lerp(.04, .22, cl((p.y-28.05)/1.0))); car.rotation_euler = (0, 0, a); car.scale = (1.25,)*3
anim(car, f, 'location', 'rotation_euler')

# trafik latar: (paksi, garis jalan, lorong, mula, laju, warna)
TRAFIK = [('x', 4, 0.5, -46, 3.0, 'white'), ('x', 4, -0.5, 34, -2.6, 'goldm'), ('y', -4, -0.5, 42.4, -2.4, 'white'), ('y', -4, 0.5, -34, 2.2, 'stone'), ('y', -20, 0.5, -10, 2.0, 'white'), ('y', -20, -0.5, 62, -2.3, 'goldm'), ('x', 20, 0.5, -63.5, 2.2, 'white'), ('x', 20, -0.5, 22, -2.0, 'stone'), ('x', 36, 0.5, -60, 1.9, 'white'), ('x', 36, -0.5, -0.7, -2.1, 'goldm'), ('y', -36, 0.5, 11.4, 1.6, 'white'), ('y', 12, 0.5, -20, 2.0, 'white'), ('x', -12, -0.5, 30, -2.2, 'white')]
def traf(q, t): return q[3]+q[4]*t
CM = {}
for ax, line, lane, p0, v, m in TRAFIK:
    if m not in CM:
        b = MB().box(0, 0, .14, 1.35, .62, .24, m).box(-.08, 0, .36, .74, .54, .22, 'glass').box(-.08, 0, .56, .62, .52, .04, m)
        for x in (-.42, .42):
            for y in (-.3, .3): b.cyl(0, 0, -.05, .14, .1, 'black', seg=16, M=Matrix.Translation((x, y, .14)) @ Matrix.Rotation(math.pi/2, 4, 'X'))
        CM[m] = b.mesh('trafik')
    # memandu di sebelah kiri
    side = (1 if v > 0 else -1)*(1 if ax == 'x' else -1)*.5
    o = place(CM[m], 'trafik', rot=(0, 0, (0 if v > 0 else math.pi)+(math.pi/2 if ax == 'y' else 0)), scale=(1.1,)*3)
    def f(t, o=o, ax=ax, line=line, side=side, p0=p0, v=v): o.location = (p0+v*t, line+side, .01) if ax == 'x' else (line+side, p0+v*t, .01)
    anim(o, f, 'location', raw=True)
    for i in range(0, 601, 3):                     # tiada pelanggaran dengan kereta utama
        t = i/30; h = on_route(car_s(t)); q = (p0+v*t, line+side) if ax == 'x' else (line+side, p0+v*t)
        if math.hypot(h.x-q[0], h.y-q[1]) < 2.0: print('AWAS kereta', ax, line, p0, v, round(t, 1), flush=True); break

def person(x, y, z, shirt, parent, t0, k=1.0, hair='black'):
    b = MB().cyl(0, 0, 0, .13, .34, 'deep', .11, seg=14).cyl(0, 0, .32, .16, .34, shirt, .1, seg=14).ball(0, 0, .8, .135, 'skin').ball(0, .03, .84, .14, hair)
    o = b.obj('orang', (x, y, z), parent); pop(o, t0, .35, 2, base=k); return o

# ------------------------------------------------------------------ 1 RANCANG KEWANGAN
def station(k):
    e = empty(f'S{k+1}', STC[k]); pad().box(0, 0, .14, 5.5, 5.5, .06, 'white').obj('tapak', parent=e, bevel=.03)
    b = MB()
    for q in (-1, 1): b.box(0, q*2.6, .2, 5.28, .07, .02, 'gold').box(q*2.6, 0, .2, .07, 5.28, .02, 'gold')
    b.obj('bingkai', parent=e)
    n = text(str(k+1), 4.6, 'goldm', (-.15, .15, .2), e, (0, 0, math.pi/4), .16, 900)      # nombor langkah, hilang bila model muncul
    t0 = CUT[k]-.95
    def f(t, n=n, t0=t0): n.scale = (max(.001, 1-io(lin(t, t0, t0+.25))),)*3
    anim(n, f, 'scale', raw=True)
    return e
Q = .2
e = station(0); T = CUT[0]-.12; K = 0.62
cb = empty('papan', (-.75, .9, Q), e, (math.radians(-7), 0, math.radians(24))); pop(cb, T-.25, .5, 1.3)
MB().box(0, 0, 0, 2.9, .16, 3.9, 'navy').obj('klip', parent=cb, bevel=.07)
MB().box(0, -.1, .18, 2.5, .06, 3.3, 'paper').obj('kertas', parent=cb, bevel=.02)
MB().box(0, -.12, 3.45, 1.1, .2, .42, 'gold').cyl(0, 0, -.1, .2, .2, 'gold', M=Matrix.Translation((0, -.12, 3.9)) @ Matrix.Rotation(math.pi/2, 4, 'X')).obj('klipemas', parent=cb, bevel=.05)
for i, w in enumerate(['DSR', 'CCRIS', 'CTOS']):
    z = 2.75-i*.95
    MB().box(-.8, -.16, z-.27, .54, .06, .54, 'stone').obj('kotak', parent=cb, bevel=.05)
    text(w, .52, 'deep', (-.36, -.15, z), cb, align='LEFT', ext=.02)
    q = tick(.62, 'green', (-.8, -.22, z+.02), cb, .13, .04); pop(q, T+.18+i*.13, .3, 2.6)
b = [(1.35, 1.7, 9), (2.05, .75, 6), (2.0, -.35, 3)]
for i, (x, y, n) in enumerate(b):
    for k in range(n):
        m = MB().cyl(0, 0, 0, .42, .15, 'gold', seg=36).cyl(0, 0, .15, .32, .012, 'goldm', seg=36)
        o = m.obj('syiling', (x, y, Q), e, bevel=.02)
        def f(t, o=o, k=k, i=i, x=x, y=y):
            q = lin(t, T+.02+i*.07+k*.04, T+.3+i*.07+k*.04); o.location = (x, y, Q+k*.168+(1-out3(q))*3.2); o.scale = (max(.001, min(1, q*4)),)*3
        anim(o, f, 'location', 'scale')
cal = empty('kalkulator', (-.35, -1.75, Q), e, (0, 0, math.radians(6))); pop(cal, T-.1, .45)
b = MB().box(0, 0, 0, 1.5, 1.9, .24, 'deep'); b.obj('kbadan', parent=cal, bevel=.08)
b = MB().box(0, .62, .24, 1.2, .42, .03, 'screen')
for i in range(4):
    for j in range(3): b.box(-.45+i*.3, .16-j*.36, .24, .22, .26, .07, 'gold' if i == 3 else 'white')
b.obj('kbutang', parent=cal, bevel=.02)
person(1.6, -1.9, Q, 'goldm', e, T+.1, 1.25); person(2.05, -2.15, Q, 'navy', e, T+.18, 1.15, 'trunk')

# ------------------------------------------------------------------ rumah moden (dipakai langkah 2 & 5)
def modern_house(part, acc='wood', roof='roof'):
    b = MB()
    if part == 'slab': b.box(0, 0, 0, 4.3, 3.7, .12, 'stone').box(-1.15, -2.15, 0, 1.5, 1.0, .06, 'stone')
    if part == 'g':
        b.box(.75, .15, .12, 2.6, 3.0, 1.15, 'ivory').box(-1.25, .35, .12, 1.5, 2.6, 1.05, 'white')
        b.box(-1.25, -.97, .14, 1.16, .06, .82, acc)
        for i in range(4): b.box(-1.25, -1.01, .24+i*.2, 1.1, .02, .02, 'deep')
        b.box(.15, -1.38, .12, .5, .08, .92, 'navy').box(.3, -1.44, .5, .05, .05, .16, 'gold')
        b.box(.15, -1.55, .12, .8, .4, .05, 'stone').box(.75, -1.75, 1.12, 2.6, .85, .08, 'white').cyl(1.95, -2.05, .12, .05, 1.0, 'white')
    if part == 'gw':
        b.box(1.3, -1.38, .4, 1.2, .06, .66, 'GL').box(2.06, .3, .4, .06, 1.7, .62, 'GL')
    if part == 'f': b.box(.1, .1, 1.27, 4.3, 3.4, .12, 'white')
    if part == 'u':
        b.box(.35, .3, 1.39, 3.4, 2.6, 1.05, 'white').box(-.75, -1.02, 1.39, 1.0, .1, 1.05, acc)
        b.box(1.0, -1.42, 1.39, 2.2, .04, .3, 'glass2').box(2.08, -1.2, 1.39, .04, .45, .3, 'glass2')
    if part == 'uw':
        b.box(1.0, -1.02, 1.5, 1.5, .06, .76, 'GL').box(-.75, -1.08, 1.68, .6, .05, .5, 'GL').box(2.06, .3, 1.62, .06, 1.5, .56, 'GL')
    if part == 'r': b.gable(.35, .3, 2.44, 3.4, 2.6, .85, roof, .26, wall='white')
    return b
def whole_house(acc, roof):
    b = MB(); o = []
    for p in ('slab', 'g', 'gw', 'f', 'u', 'uw', 'r'): o.append(modern_house(p, acc, roof))
    return o
MATS['GL'] = MATS['glass']

# ------------------------------------------------------------------ 2 PILIH RUMAH
e = station(1); T = CUT[1]-.12; K = 0.62
g = empty('galeri', (-.2, 1.75, Q), e); pop(g, T-.3, .5, 1.1, 'z')
b = MB().box(0, 0, 0, 3.9, 1.5, .1, 'stone').box(0, 0, .1, 3.5, 1.2, 1.2, 'glass2').box(0, -.1, 1.3, 4.2, 1.8, .16, 'white').box(0, -.1, 1.46, 3.9, 1.5, .03, 'deep')
for i in range(8): b.box(-1.75+i*.5, -.63, .1, .05, .06, 1.2, 'white')
for x in (-2, 2): b.cyl(x, -.88, 0, .05, 1.3, 'gold')
b.obj('galerib', parent=g, bevel=.02)
sg = empty('papan logo', (.75, -.45, 1.46), g)
MB().box(0, .06, 0, 2.9, .1, 2.0, 'white').box(0, .06, -.02, 3.0, .14, .08, 'gold').obj('ptanda', parent=sg, bevel=.03); logo(2.5, (0, -.005, 1.03), sg)
HS = [(-1.8, -.35, 'wood', 'roof'), (.1, -1.0, 'goldm', 'navy'), (1.95, -.35, 'wood', 'roof')]
for i, (x, y, ac, rf) in enumerate(HS):
    h = empty(f'unit{i}', (x, y, Q), e); k = .3 if i != 1 else .37
    MB().cyl(0, 0, 0, 2.55, .22, 'gold' if i == 1 else 'stone', seg=48).obj('podium', parent=h, bevel=.05)
    for o in whole_house(ac, rf): o.obj('h', (-.1, .15, .22), h, .02)
    def f(t, h=h, i=i, x=x, y=y, k=k):
        q = max(.001, back(lin(t, T-.05+i*.08, T+.35+i*.08), 1.7)); pk = io(lin(t, T+.55, T+.85))
        s = k*q*(1+.22*pk if i == 1 else 1-.1*pk); h.scale = (s, s, s); h.location = (x, y, Q+(.32*pk if i == 1 else 0))
    anim(h, f, 'scale', 'location')
pin = empty('pin', (0, 0, 0), e)
MB().cyl(0, 0, 0, .001, 1.0, 'gold', .43, seg=40).obj('pb', parent=pin)
b = MB(); b.ball(0, 0, 1.18, .5, 'gold', sub=4).ball(.2, -.24, 1.24, .27, 'white', sub=3); b.obj('pa', parent=pin)
def f(t):
    q = lin(t, T+.42, T+.72); pin.location = (.1, -1.0, Q+2.2+(1-back(q, 1.2))*3+.07*math.sin((t-T)*7)*lin(t, T+.8, T+1)); pin.scale = (1.15*max(.001, min(1, q*3)),)*3
anim(pin, f, 'location', 'scale')
person(-1.75, -2.0, Q, 'navy', e, T+.1, 1.2); person(-1.3, -2.15, Q, 'goldm', e, T+.16, 1.12, 'trunk')

# ------------------------------------------------------------------ 3 MOHON PINJAMAN
e = station(2); T = CUT[2]-.12; K = 0.62
bk = empty('bank', (-.3, .75, Q), e); pop(bk, T-.3, .5, 1.1, 'z')
b = MB()
for i in range(3): b.box(0, -.15-i*-.0, i*.14, 4.9-i*.3, 3.7-i*.3, .14, 'stone')
b.box(0, .25, .42, 3.9, 2.4, 1.9, 'ivory').box(0, -.96, .42, .8, .06, 1.3, 'deep').box(0, -1.0, .42, .04, .04, 1.3, 'gold')
for x in (-1.15, 1.15): b.box(x, -.96, .75, .55, .05, .9, 'glass')
for y in (-.4, .35, 1.05): b.box(1.96, y, .75, .05, .42, .9, 'glass')
b.box(0, 0, 2.32, 4.5, 3.1, .5, 'white').box(0, 0, 2.82, 4.7, 3.3, .1, 'navy')
b.gable(0, 0, 2.92, 4.4, 3.0, .75, 'navy', .15, axis='y', wall='white'); b.obj('bankb', parent=bk, bevel=.025)
b = MB()
for i in range(5):
    x = -1.8+i*.9; b.cyl(x, -1.3, .42, .17, 1.9, 'white', .145, seg=24).box(x, -1.3, .42, .42, .42, .1, 'white').box(x, -1.3, 2.2, .42, .42, .12, 'white')
b.obj('tiang', parent=bk)
text('BANK', .95, 'gold', (.35, -2.62, .36), bk, ext=.09, w=900)
dc = empty('borang', (0, 0, 0), e)
MB().box(0, .03, -.05, 1.07, .05, 1.37, 'navy').box(0, 0, 0, .95, .05, 1.25, 'paper').box(0, -.035, .95, .95, .02, .3, 'navy').box(0, -.035, .74, .7, .02, .06, 'ink').box(0, -.035, .58, .7, .02, .06, 'ink').box(0, -.035, .42, .5, .02, .06, 'ink').box(.22, -.035, .16, .3, .02, .1, 'gold').obj('bor', parent=dc)
def f(t):
    q = lin(t, T+.28, T+.86); k = q*q*(3-2*q); a, b = Vector((1.5, -2.5, Q+.5)), Vector((-.3, -.7, Q+.5))
    p = a.lerp(b, k); dc.location = (p.x, p.y, p.z+1.5*math.sin(math.pi*k)); s = back(lin(t, T-.1, T+.18))*lerp(1.75, .45, k**2)*(1-lin(t, T+.82, T+.88))
    dc.scale = (max(.001, s),)*3; dc.rotation_euler = (0, 0, .5*math.sin(math.pi*k))
anim(dc, f, 'location', 'scale', 'rotation_euler')
bd = empty('lulus', (.1, -.2, Q+5.15), e); D = Matrix.Rotation(math.pi/2, 4, 'X')
MB().cyl(0, 0, -.12, 1.0, .24, 'green', seg=56, M=D).obj('cakera', parent=bd, bevel=.05)
MB().cyl(0, 0, -.09, 1.13, .18, 'gold', seg=56, M=D).obj('rim', parent=bd, bevel=.04)
tick(1.25, 'white', (0, -.15, .02), bd, .27, .06)
def f(t):
    k = max(.001, back(lin(t, T+.84, T+1.12), 2)); bd.scale = (k,)*3; bd.rotation_euler = (0, 0, math.radians(26)+(1-out3(lin(t, T+.84, T+1.25)))*2.4)
anim(bd, f, 'scale', 'rotation_euler')
b = MB()
for x, y in ((-2.3, -1.75), (2.4, 2.4)): b.cypress(0, 0, 0, 1.3); o = b.obj('pk', (x, y, Q), e); pop(o, T, .4); b = MB()

# ------------------------------------------------------------------ 4 TANDATANGAN PERJANJIAN
e = station(3); T = CUT[3]-.12; K = 0.62
o = MB().box(0, .1, 0, 4.9, 4.7, .28, 'navy').box(0, .1, .28, 4.6, 4.4, .02, 'gold').box(0, .1, .3, 4.5, 4.3, .012, 'deep').obj('meja', (0, 0, Q), e, .02); pop(o, T-.45, .45, 1.2)
dk = empty('dokumen', (0, .2, Q+1.0), e, (math.radians(33), 0, 0)); pop(dk, T-.3, .5, 1.2, base=1.12)
MB().box(.12, .1, -.12, 3.3, 4.2, .05, 'stone').box(.06, .05, -.06, 3.3, 4.2, .05, 'ivory').box(0, 0, 0, 3.3, 4.2, .05, 'paper').box(0, 1.72, .05, 3.3, .76, .012, 'navy').obj('kerta', parent=dk)
text('PERJANJIAN', .4, 'white', (0, 1.72, .07), dk, (0, 0, 0), .01, 800)
b = MB()
for i, w in enumerate([2.7, 2.7, 2.7, 2.0, 2.7, 2.4]): b.box(-1.35+w/2, 1.02-i*.28, .05, w, .09, .012, 'ink')
b.box(-.35, -1.62, .05, 2.0, .035, .014, 'deep'); b.obj('baris', parent=dk)
c = bpy.data.curves.new('tt', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .034; c.bevel_resolution = 2; c.materials.append(MATS['navy'])
SP = []
for i in range(121):
    u = i/120; SP.append(Vector((-1.25+1.75*u+.13*math.sin(u*22), -1.33+.27*math.sin(u*22+1.2)*(1-.55*u)+.05*math.sin(u*9), .08)))
s = c.splines.new('POLY'); s.points.add(120)
for i, p in enumerate(SP): s.points[i].co = (*p, 1)
sig = place(c, 'tandatangan', parent=dk)
SG = lambda t, T=T: io(lin(t, T+.18, T+.85))
def f(t): c.bevel_factor_end = max(.0001, SG(t))
anim(c, f, 'bevel_factor_end')
pen = empty('pen', parent=dk)
b = MB().cyl(0, 0, 0, .012, .32, 'gold', .1, seg=24).cyl(0, 0, .32, .12, .1, 'gold', seg=24).cyl(0, 0, .42, .125, 1.5, 'navy', seg=24).cyl(0, 0, 1.92, .135, .1, 'gold', seg=24).cyl(0, 0, 2.02, .13, .75, 'navy', .11, seg=24).box(.15, 0, 2.05, .04, .07, .65, 'gold')
b.obj('penb', parent=pen, rot=(math.radians(-24), math.radians(38), 0))
def f(t):
    p = SP[int(round(SG(t)*120))]; lift = (1-out3(lin(t, T-.1, T+.2)))*2.2+1.0*io(lin(t, T+.87, T+1.2)); pen.location = (p.x+.7*io(lin(t, T+.87, T+1.2)), p.y, p.z+lift); pen.scale = (max(.001, lin(t, T-.12, T)),)*3
anim(pen, f, 'location', 'scale')
se = empty('mohor', (1.05, -1.2, .06), dk); b = MB()
b.poly([((.44 if k % 2 else .37)*math.cos(k*math.pi/16), (.44 if k % 2 else .37)*math.sin(k*math.pi/16)) for k in range(32)], 0, .07, 'gold').cyl(0, 0, .07, .29, .03, 'goldm', seg=32); b.obj('mh', parent=se)
tick(.34, 'white', (0, 0, .11), se, .08, .02, (0, 0, 0)); pop(se, T+.8, .3, 3)

# ------------------------------------------------------------------ 5 TERIMA KUNCI
e = station(4); T = CUT[4]-.12; K = 0.5
MB().box(0, 0, .2, 5.4, 5.4, .03, 'grass').box(-1.4, -2.05, .2, 1.5, 1.5, .05, 'stone').box(.05, -2.1, .2, .6, 1.4, .045, 'sand').obj('laman', parent=e)
MATS['GL'] = MATS['glow']
H0 = Vector((-.2, .45, Q+.03))
TB = {'slab': T-.42, 'g': T-.3, 'gw': T-.05, 'f': T-.08, 'u': T+.06, 'uw': T+.3, 'r': T+.3}
for p, t0 in TB.items():
    o = modern_house(p, 'wood', 'navy').obj('rumah_'+p, H0, e, .02)
    def f(t, o=o, t0=t0, p=p):
        k = lin(t, t0, t0+.36)
        if k <= 0: o.scale = (.001,)*3; return
        if p in 'gu': o.scale = (1, 1, max(.001, back(k, 1.2))); o.location = H0+Vector((0, 0, (1-back(k, 1.2))*({'g': .12, 'u': 1.39}[p])))
        else: o.scale = (max(.001, min(1, k*4)),)*3; o.location = H0+Vector((0, 0, (1-out3(k))*2.6))
    anim(o, f, 'scale', 'location')
cr = empty('kren', (-2.55, 2.65, Q), e); b = MB()
for k in range(17): b.box(0, 0, k*.42, .34, .34, .05, 'goldm')
for x in (-.15, .15):
    for y in (-.15, .15): b.box(x, y, 0, .05, .05, 7.0, 'goldm')
b.obj('menara', parent=cr)
jb = empty('jib', (0, 0, 7), cr); b = MB().box(0, 0, 0, .5, .5, .45, 'navy').box(1.7, 0, .45, 5.6, .07, .07, 'goldm').box(1.7, 0, .75, 4.6, .05, .05, 'goldm').box(-1.0, 0, .1, .5, .4, .4, 'stone').box(2.7, 0, -1.8, .025, .025, 2.3, 'black').box(2.7, 0, -2.0, .8, .8, .1, 'white')
for k in range(14): b.box(-.7+k*.37, 0, .45, .04, .05, .32, 'goldm')
b.obj('jibb', parent=jb)
def f(t): jb.rotation_euler = (0, 0, lerp(-1.25, .15, io(lin(t, T-.8, T+.45))))
anim(jb, f, 'rotation_euler')
def f(t): cr.location = (-2.55, 2.65, Q-9*io(lin(t, T+.42, T+.95)))
anim(cr, f, 'location')
b = [(2.4, -1.5, .8, 'leaf1'), (2.4, -.3, 1.0, 'leaf2'), (2.4, 2.3, 1.5, 'leaf3'), (-2.45, -2.3, 1.1, 'leaf1'), (.9, 2.45, 1.4, 'leaf1')]
for i, (x, y, k, m) in enumerate(b): o = MB().tree(0, 0, 0, 1, m).obj('pokok', (x, y, Q), e); pop(o, T+.45+i*.04, .35, 2, base=k)
person(.75, -2.2, Q, 'navy', e, T+.72, 1.35); person(1.25, -2.3, Q, 'goldm', e, T+.78, 1.2, 'trunk')
key = empty('kunci', parent=e); D = Matrix.Rotation(math.pi/2, 4, 'X')
bpy.ops.mesh.primitive_torus_add(major_radius=.55, minor_radius=.16, major_segments=56, minor_segments=20, rotation=(math.pi/2, 0, 0)); to = bpy.context.object
to.data.materials.append(MATS['gold']); [setattr(p, 'use_smooth', True) for p in to.data.polygons]; to.parent = key; to.location = (0, 0, 1.75)
MB().cyl(0, 0, -.35, .15, 1.62, 'gold', seg=28).cyl(0, 0, 1.0, .23, .14, 'gold', seg=28).cyl(0, 0, .8, .2, .08, 'gold', seg=28).box(.32, 0, -.3, .5, .18, .22, 'gold').box(.27, 0, .06, .4, .18, .2, 'gold').obj('batang', parent=key, bevel=.03)
def f(t):
    k = lin(t, T+.6, T+1.0); hov = .07*math.sin((t-T)*4)*lin(t, T+1, T+1.4)
    key.location = (.55, -1.5, Q+3.7+(1-back(k, 1.3))*5+hov); s = 1.3*max(.001, min(1, k*3)); key.scale = (s,)*3
    key.rotation_euler = (0, 0, math.radians(35)+(1-out3(lin(t, T+.6, T+1.35)))*5.2+.18*math.sin(max(0, t-T-1.35)*2.2))
anim(key, f, 'location', 'scale', 'rotation_euler')
fob = empty('fob', (.0, 0, 1.2), key)

# ------------------------------------------------------------------ cahaya
sun = bpy.data.lights.new('matahari', 'SUN'); so = place(sun, 'matahari'); sun.angle = math.radians(2.6)
def f(t):
    k = io(lin(t, 11.0, 16.0)); d = Vector((lerp(-.62, -.9, k), lerp(-.62, -.55, k), lerp(.95, .72, k)))
    so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
anim(so, f, 'rotation_euler', raw=True)
def f(t):
    k = io(lin(t, 11.0, 16.0)); sun.energy = lerp(4.3, 4.3, k); sun.color = (1, lerp(.92, .80, k), lerp(.78, .55, k))
anim(sun, f, 'energy', 'color', raw=True)
GL = next(n for n in MATS['glow'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']
next(n for n in MATS['glow'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Color'].default_value = hexlin('FFC868')
anim(GL, lambda t: setattr(GL, 'default_value', 1.5*io(lin(t, T+.55, T+1.0))), 'default_value')
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs['Color'])
rp.color_ramp.elements[0].color = hexlin('F7E7CF'); rp.color_ramp.elements[1].color = hexlin('A9C1EA'); rp.color_ramp.elements[1].position = .7
bg.inputs['Strength'].default_value = .62

# ------------------------------------------------------------------ kamera
V = A.fmt == 'v'
cd = bpy.data.cameras.new('kam'); cam = place(cd, 'kam'); S.camera = cam; cd.type = 'ORTHO'; cd.clip_end = 400; cd.sensor_fit = 'HORIZONTAL'
fw = Vector((-1, 1, 0)).normalized()*math.cos(el)+Vector((0, 0, -math.sin(el)))
cam.rotation_euler = (-fw).to_track_quat('Z', 'Y').to_euler()
RGT = Vector((1, 1, 0)).normalized(); UP = RGT.cross(fw)
# lebar bingkai (unit), anjakan stesen dari pusat (pecahan lebar): kanan+, atas+
W0, WS, WE = (26, 10.9, 14.5) if V else (46, 21.5, 27)
OX, OY = (0, -.1) if V else (.215, -.03)
CZ = [1.7, 1.75, 2.5, 1.0, 2.55]
def cam_state(t):
    pts = [STC[k]+Vector((0, 0, CZ[k])) for k in range(5)]
    p = pts[0].copy()
    for k in range(1, 5): p += (pts[k]-pts[k-1])*io(lin(t, CUT[k]-.52, CUT[k]+.45))
    W = WS
    W += (W0-WS)*(1-io(lin(t, .45, 2.45)))
    for k in range(5):                       # tolak masuk perlahan semasa berhenti, lega semasa bergerak
        a, b = CUT[k]+.3, CUT[k+1]-.55; W -= .055*WS*lin(t, a, b)*(1-io(lin(t, b, b+.5)) if k < 4 else 1)
    W += (WE-WS)*io(lin(t, 17.3, 18.6)) + .03*WE*lin(t, 18.3, 20)
    k0 = io(lin(t, .45, 2.45)); ke = io(lin(t, 17.3, 18.6))
    ox, oy = OX*k0, lerp(-.12 if V else -.05, OY, k0)
    if V: oy = lerp(oy, -.36, ke)
    return p - RGT*ox*W - UP*oy*W, W
def f(t): p, W = cam_state(t); cam.location = p - fw*120
anim(cam, f, 'location', raw=True)
anim(cd, lambda t: setattr(cd, 'ortho_scale', cam_state(t)[1]), 'ortho_scale', raw=True)

# ------------------------------------------------------------------ bake keyframe
LAST = {}
for fr in range(1, N+1):
    t = (fr-1)/FPS
    for o, fn, paths in ANIM:
        fn(t)
        for q in paths:
            v = getattr(o, q); v = tuple(v) if hasattr(v, '__len__') else v
            st = LAST.get((id(o), q))
            if st and st[0] == v: continue
            if st and st[1] < fr-1:                # tutup tempoh pegun sebelum nilai berubah
                fn((fr-2)/FPS); o.keyframe_insert(q, frame=fr-1); fn(t)
            o.keyframe_insert(q, frame=fr); LAST[(id(o), q)] = (v, fr)

# ------------------------------------------------------------------ render
r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = (1080, 1920) if V else (1920, 1080)
r.resolution_percentage = round(A.scale*100); r.fps = FPS; S.frame_start, S.frame_end = 1, N
r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .4
r.image_settings.file_format = 'PNG'; r.image_settings.compression = 15
c = S.cycles; c.samples = A.spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False
c.sample_clamp_indirect = 3; c.pixel_filter_type = 'BLACKMAN_HARRIS'
c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.use_light_tree = False
c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = 1; w.light_settings.distance = 6
S.view_settings.view_transform = 'Khronos PBR Neutral'; S.view_settings.exposure = -.05
if A.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.save))
fr = range(1, N+1)
if A.frames: fr = range(*[int(x)+i for i, x in enumerate(A.frames.split('-'))]) if '-' in A.frames else [int(x) for x in A.frames.split(',')]
for f_ in fr:
    p = os.path.abspath(os.path.join(A.out, f'{f_:04d}.png'))
    if os.path.exists(p) and not A.frames: continue
    t0 = time.time(); S.frame_set(f_); r.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', f_, round(time.time()-t0, 1), flush=True)
