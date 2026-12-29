"""Shared 3D world for all clips: Malaysian single-storey terrace row on a white circular platform.
Usage: python scene.py OUTDIR --clip clip1/timing.json --frames 0-299 --size 720x1280 --spp 32
Frames are RGBA PNG; the blue background, titles and subtitles are added by overlay.html."""
import bpy, bmesh, addon_utils, math, random, json, sys, os, argparse
from mathutils import Vector, Matrix, noise

addon_utils.enable("cycles")
R = random.Random(7)

# ---------- helpers ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("cycles")

def srgb(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)

def mat(name, col, rough=.6, metal=0, emit=0, col2=None, scale=(1, 1, 1), nscale=4, bump=0, coat=0, lo=.35, hi=.65):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = srgb(col)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = srgb(col); b.inputs["Emission Strength"].default_value = emit
    if col2 or bump:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); n = nt.nodes.new("ShaderNodeTexNoise")
        mp.inputs["Scale"].default_value = scale; n.inputs["Scale"].default_value = nscale; n.inputs["Detail"].default_value = 4
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        if col2:
            r = nt.nodes.new("ShaderNodeValToRGB")
            r.color_ramp.elements[0].position = lo; r.color_ramp.elements[1].position = hi
            r.color_ramp.elements[0].color = srgb(col); r.color_ramp.elements[1].color = srgb(col2)
            nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
            nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

M = {}
def mats():
    M.update(
        plat=mat("plat", "FFFFFF", .28, coat=.3), glow=mat("glow", "4FB4FF", emit=3.0),
        wall=mat("wall", "FBFAF6", .7), grey=mat("grey", "8E98A3", .7), band=mat("band", "3A434E", .6),
        wood=mat("wood", "9A5A2B", .45, col2="C98A4E", scale=(9, 9, .7), nscale=2.2),
        woodh=mat("woodh", "8A4F26", .4, col2="B87A42", scale=(1, 9, 9), nscale=2.2),
        roof=mat("roof", "8C6A5A", .6, col2="A9877A", nscale=2.5), ridge=mat("ridge", "7A5A4C", .6),
        beam=mat("beam", "A39A93", .65), board=mat("board", "938C88", .6), cream=mat("cream", "F6E8CC", .7), door=mat("door", "4A2C22", .35, col2="5C382A", scale=(6, 6, .6), nscale=2),
        drive=mat("drive", "4C535C", .7, col2="626A74", nscale=2.2, bump=.15),
        glass=mat("glass", "2E5B7C", .06, col2="4E86AB", nscale=.35, coat=.6), frame=mat("frame", "22272E", .4),
        steel=mat("steel", "2A3038", .35, .4), paver=mat("paver", "D9D6CE", .8, col2="C8C4BA", nscale=5),
        path=mat("path", "EFECE4", .75, col2="DDD9CE", nscale=4), lawn=mat("lawn", "57A83A", .9, col2="7CC552", nscale=.8, bump=.25),
        blade=mat("blade", "6DBB46", .8, col2="8AD05C", nscale=.6), leafA=mat("leafA", "3C8F35", .75, col2="6BBB49", nscale=2.2, bump=.5),
        leafB=mat("leafB", "4FA63C", .75, col2="8ACB55", nscale=2.2, bump=.5), palm=mat("palm", "3F9A3E", .5, col2="74BF4A", nscale=1.0),
        bark=mat("bark", "7B5A3E", .85, col2="9C7855", scale=(1, 1, 6), nscale=2), pot=mat("pot", "F4F1EA", .5),
        pink=mat("pink", "FF6FA3", .5), yellow=mat("yellow", "FFC93C", .5), soil=mat("soil", "6A4A33", .9),
        lamp=mat("lamp", "FFE7B8", emit=4), cloud=mat("cloud", "FFFFFF", .9),
        gold=mat("gold", "FFB81C", .22, .35, coat=.6), orange=mat("orange", "FF8A1F", .25, coat=.8), white=mat("white", "FFFFFF", .3, coat=.5))

G = {}
def group(name, pivot, t0, dur=.7, kind="pop"):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = pivot; G[name] = dict(o=e, p=Vector(pivot), t0=t0, dur=dur, kind=kind); return name

def add(me, m, g, bevel=0, smooth=False):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(M[m])
    if smooth: me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    if g:
        o.parent = G[g]["o"]; o.matrix_parent_inverse = Matrix.Translation(-G[g]["p"])
    return o

def box(x0, x1, y0, y1, z0, z1, m, g, bevel=.02):
    x0, x1 = min(x0, x1), max(x0, x1)
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me = bpy.data.meshes.new("box"); me.from_pydata(v, [], f); return add(me, m, g, bevel)

def cyl(x, y, z0, z1, r0, r1, m, g, seg=32, bevel=0, smooth=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=z1-z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(x, y, (z0+z1)/2))
    me = bpy.data.meshes.new("cyl"); bm.to_mesh(me)
    for p in me.polygons: p.use_smooth = smooth and abs(p.normal.z) < .9
    return add(me, m, g, bevel)

def blob(c, r, m, g, amp=.16, freq=2.2, sub=4, squash=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    off = Vector((R.uniform(0, 50), R.uniform(0, 50), R.uniform(0, 50)))
    for v in bm.verts:
        n = noise.noise(v.co*freq+off) + .5*noise.noise(v.co*freq*2.6+off)
        v.co = v.co*(1+amp*n)*r; v.co.z *= squash; v.co += Vector(c)
    me = bpy.data.meshes.new("blob"); bm.to_mesh(me); return add(me, m, g, smooth=True)

# ---------- architecture (modelled on the developer's reference photo) ----------
W = 6.0; FY = -1.7; BY = 5.7; CY = -4.9; YARD = -5.9       # facade, back wall, porch beam line, front boundary
EY, EZ, RY, RZ = -5.35, 3.3, .3, 5.65                      # front eave and main ridge (y, z)
def unit(i, x):
    g = group(f"unit{i}", (x+W/2, 2, 0), .3+.2*i, .85, "grow")
    X = (lambda a: x+W-a) if i % 2 == 0 else (lambda a: x+a)    # neighbouring units are mirrored
    box(X(0), X(W), FY, BY, 0, .16, "paver", g); box(X(.02), X(W-.02), FY, BY, .1, 3.25, "wall", g, .01)
    def win(p, q, z0=.62, z1=2.36):                            # tall narrow window, black frame, two transoms
        box(X(p), X(q), FY-.07, FY+.02, z0, z1, "frame", g, .01)
        cuts = [z0+.05, z0+.42, z1-.42, z1-.05]
        for k in range(3): box(X(p+.05), X(q-.05), FY-.085, FY-.06, cuts[k]+.02, cuts[k+1]-.02, "glass", g, 0)
    for k in range(3): win(.62+k*.74, 1.12+k*.74)
    win(4.68, 5.32)
    box(X(3.0), X(4.36), FY-.07, FY, .16, 2.12, "frame", g, .01)       # double-leaf timber door
    for p, q in ((3.06, 3.67), (3.69, 4.30)):
        box(X(p), X(q), FY-.11, FY-.05, .18, 2.06, "door", g, .01)
        for u, v in ((.32, .95), (1.1, 1.9)): box(X(p+.1), X(q-.1), FY-.13, FY-.1, u, v, "door", g, .02)
    box(X(3.58), X(3.62), FY-.19, FY-.12, .95, 1.25, "steel", g, .008); box(X(3.74), X(3.78), FY-.19, FY-.12, .95, 1.25, "steel", g, .008)
    box(X(2.9), X(4.46), FY-.35, FY, 0, .17, "path", g, .01)            # door step
    # porch: ceiling, taupe beams
    box(X(0), X(W), CY-.2, FY, 3.06, 3.14, "wall", g, 0)
    box(X(0), X(W), CY-.2, CY+.18, 2.72, 3.22, "beam", g, .015)
    for lx in (1.6, 4.4): cyl(X(lx), -3.2, 3.02, 3.06, .13, .13, "lamp", g, 20)
    l = bpy.data.lights.new("porch", "AREA"); l.shape = "RECTANGLE"; l.size = 4.6; l.size_y = 1.8; l.energy = 85; l.color = (1, .95, .87)
    lo = bpy.data.objects.new("porch", l); bpy.context.scene.collection.objects.link(lo); lo.location = (x+W/2, -3.7, 2.68); lo.rotation_euler = (math.radians(28), 0, 0)
    lo.parent = G[g]["o"]; lo.matrix_parent_inverse = Matrix.Translation(-G[g]["p"])
    # dark stamped-concrete driveway across the whole porch
    box(X(.05), X(W-.05), YARD-.15, FY, 0, .1, "drive", g, .01)
    # cream three-block gate pillars with grey grooves, frame and cap
    for p, o in ((.42, -1), (W-1.02, 1)):
        for k in range(3): box(X(p), X(p+.6), YARD-.3, YARD+.3, .05+k*.55, .56+k*.55, "cream", g, .02)
        box(X(p+.03), X(p+.57), YARD-.27, YARD+.27, .05, 1.7, "beam", g, 0)
        s0 = p-.1 if o < 0 else p+.6; box(X(s0), X(s0+.1), YARD-.34, YARD+.34, 0, 1.72, "beam", g, .01)
        box(X(p-.14), X(p+.74), YARD-.36, YARD+.36, 1.7, 1.82, "beam", g, .015)
    box(X(W-.86), X(W-.56), YARD-.325, YARD-.28, 1.38, 1.46, "steel", g, .006)   # letterbox slot
    box(X(0), X(.32), YARD-.1, YARD+.1, 0, 1.4, "wall", g, .01); box(X(W-.32), X(W), YARD-.1, YARD+.1, 0, 1.4, "wall", g, .01)

def column(x, g):                                             # shared column, ceiling beam and low party wall
    box(x-.2, x+.2, CY-.2, CY+.2, 0, 2.75, "beam", g, .015); box(x-.12, x+.12, CY, FY, 2.8, 3.1, "beam", g, .01)
    box(x-.08, x+.08, YARD, FY, 0, 1.4, "wall", g, .02)

def mesh(name, v, f, m, g, bevel=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(me, m, g, bevel)

HEX = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def roof():
    g = group("roof", (0, 1, 3.3), 1.05, .75, "drop"); x0, x1 = -9.35, 9.35
    for ya, yb, n in ((EY, RY, 17), (BY+.6, RY, 15)):             # main roof: overlapping courses + ribs
        for k in range(n):
            t0, t1 = k/n, min(1, (k+1.18)/n); y0, y1 = ya+(yb-ya)*t0, ya+(yb-ya)*t1; z0, z1 = EZ+(RZ-EZ)*t0+.1, EZ+(RZ-EZ)*t1+.03
            mesh("tile", [(x0, y0, z0-.09), (x1, y0, z0-.09), (x1, y1, z1-.05), (x0, y1, z1-.05), (x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], HEX, "roof", g)
        for k in range(75):
            x = x0+(x1-x0)*k/74
            mesh("rib", [(x+s, y, z+h) for y, z in ((ya, EZ+.06), (yb, RZ+.04)) for s, h in ((-.045, 0), (.045, 0), (0, .08))], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (0, 2, 1), (3, 4, 5)], "roof", g)
    box(x0, x1, RY-.14, RY+.14, RZ, RZ+.17, "ridge", g, .05)
    HW, RISE, GF = 2.2, 1.62, EY-.3                              # porch gables: half width, rise, front edge
    yback = lambda z: EY+(z-EZ)/(RZ-EZ)*(RY-EY)+.12               # where a gable surface meets the main slope
    for u in range(3):
        cx = -9+W*u+W/2
        for sg in (-1, 1):
            n = 9
            for k in range(n):
                t0, t1 = k/n, min(1, (k+1.18)/n); P = lambda t, h: (cx+sg*HW*(1-t), EZ+RISE*t+h)
                (xa, za), (xb, zb) = P(t0, .12), P(t1, .05); ba, bb = yback(za), yback(zb)
                mesh("gtile", [(xa, GF, za-.08), (xa, ba, za-.08), (xb, bb, zb-.05), (xb, GF, zb-.05), (xa, GF, za), (xa, ba, za), (xb, bb, zb), (xb, GF, zb)], HEX, "roof", g)
            y = GF+.08
            while y < yback(EZ+RISE)-.1:
                t0 = max(0, (y-.12-EY)/(RY-EY)*(RZ-EZ)/RISE)
                a = (cx+sg*HW*(1-t0), EZ+RISE*t0+.08); b = (cx, EZ+RISE+.06)
                mesh("grib", [(px, y+s, pz+h) for px, pz in (a, b) for s, h in ((-.045, 0), (.045, 0), (0, .08))], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (0, 2, 1), (3, 4, 5)], "roof", g); y += .25
            # white barge board following the slope
            o = HW+.06; q = [(cx+sg*o, EZ+.09), (cx, EZ+RISE+.13), (cx, EZ+RISE-.2), (cx+sg*(o+.02), EZ-.22), ]
            mesh("barge", [(px, yy, pz) for yy in (GF-.07, GF+.02) for px, pz in q], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "white", g, .01)
            # horizontal white fascia from the gable to the unit edge
            ex = cx+sg*(W/2+(.35 if (u == 0 and sg < 0) or (u == 2 and sg > 0) else 0)); box(min(cx+sg*(HW-.05), ex), max(cx+sg*(HW-.05), ex), EY-.09, EY+.02, EZ-.22, EZ+.1, "white", g, .01)
        box(cx-.12, cx+.12, GF-.05, yback(EZ+RISE), EZ+RISE+.06, EZ+RISE+.2, "ridge", g, .05)
        for k in range(5):                                          # grey boarded gable infill
            z0, z1 = EZ-.12+k*.33, EZ-.12+(k+1)*.33-.025; w = lambda z: max(.02, HW*(1-(z-EZ+.12)/RISE)-.02)
            mesh("board", [(cx+s*w(z), yy, z) for yy in (EY-.16+.012*k, EY-.04) for s, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))], HEX, "board", g)
        box(cx-HW, cx+HW, GF+.05, CY-.1, EZ-.2, EZ-.14, "board", g, 0)
    for x in (-9.0, 8.8):                                           # end gable walls
        mesh("endgable", [(x+s, y, z) for s in (0, .2) for y, z in ((EY+.5, 3.2), (BY, 3.2), (RY, RZ-.08))], [(2, 1, 0), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], "wall", g)
    for x, s in ((x0, -1), (x1, 1)):                                # verge boards
        for ya in (EY, BY+.6): mesh("verge", [(x+d, y, z) for d in (-.03, .03) for y, z in ((ya, EZ+.16), (RY, RZ+.12), (RY, RZ-.14), (ya, EZ-.12))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "white", g)

# ---------- landscape ----------
def tree(n, x, y, h, r, m, t0):
    g = group(n, (x, y, .1), t0); cyl(x, y, .1, h*.62, .15, .09, "bark", g, 12)
    c = Vector((x, y, h*.78)); blob(c, r, m, g, .2, 1.8, 5)
    for k in range(7):
        a = k/7*math.tau+R.uniform(-.3, .3); q = r*R.uniform(.55, .7)
        blob(c+Vector((math.cos(a)*r*.68, math.sin(a)*r*.68, R.uniform(-.3, .35)*r)), q, R.choice([m, m, "leafB"]), g, .22, 2, 4)
    blob(c+Vector((0, 0, r*.65)), r*.62, "leafB", g, .22, 2, 4)

def palm(n, x, y, h, t0, lean=.5):
    g = group(n, (x, y, .1), t0)
    N = 12; ring = 12; v = []; f = []
    P = lambda t: Vector((x+lean*t*t, y, .1+h*t))
    for i in range(N+1):
        t = i/N; rad = .17-.07*t+(.02 if i % 2 else 0)
        v += [tuple(P(t)+Vector((math.cos(a/ring*math.tau)*rad, math.sin(a/ring*math.tau)*rad, 0))) for a in range(ring)]
        if i: f += [((i-1)*ring+a, (i-1)*ring+(a+1) % ring, i*ring+(a+1) % ring, i*ring+a) for a in range(ring)]
    me = bpy.data.meshes.new("trunk"); me.from_pydata(v, [], f); add(me, "bark", g, smooth=True)
    top = P(1); v = []; f = []
    for k in range(13):
        a = k/13*math.tau+R.uniform(-.15, .15); L = R.uniform(1.7, 2.1); up = R.uniform(.35, 1.0) if k % 2 else R.uniform(.05, .4)
        d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0))
        C = lambda t: top+d*L*t+Vector((0, 0, up*t*1.4-1.5*t*t))
        S = 22
        for i in range(S):                                          # rachis + drooping leaflets
            t = .08+.92*i/S; p = C(t); q = C(t+.055); ln = .62*math.sin(math.pi*min(1, t*.86+.12))**.7
            for sg in (-1, 1):
                tip = p+s*sg*ln+d*.28+Vector((0, 0, -.32*ln-.08)); j = len(v)
                v += [tuple(p), tuple(q), tuple(tip)]; f.append((j, j+1, j+2))
    me = bpy.data.meshes.new("fronds"); me.from_pydata(v, [], f); add(me, "palm", g)
    for k in range(4): blob(top+Vector((math.cos(k*1.6)*.17, math.sin(k*1.6)*.17, -.15)), .12, "yellow", g, 0, 1, 2)

def bush(n, x, y, s, t0, flower=None):
    g = group(n, (x, y, .1), t0, .55)
    for k in range(4): blob((x+R.uniform(-.45, .45)*s, y+R.uniform(-.3, .3)*s, .1+.3*s), R.uniform(.36, .5)*s, R.choice(["leafA", "leafB"]), g, .28, 2.6, 4)
    if flower:
        for _ in range(16):
            a = R.uniform(0, math.tau); blob((x+math.cos(a)*.55*s, y+math.sin(a)*.45*s-.1, .1+R.uniform(.3, .75)*s), .065, flower, g, 0, 1, 2)

def lamp(n, x, y, t0):
    g = group(n, (x, y, .1), t0, .6); cyl(x, y, .1, .3, .16, .13, "steel", g, 20); cyl(x, y, .3, 3.0, .055, .045, "steel", g, 12)
    cyl(x, y, 3.0, 3.35, .15, .19, "lamp", g, 20); cyl(x, y, 3.35, 3.43, .26, .2, "steel", g, 24)

def platform():
    g = group("plat", (0, 0, -.8), -.35, .8, "disc")
    cyl(0, 0, -1.0, 0, 13.5, 13.5, "plat", g, 160, .22); cyl(0, 0, -.66, -.5, 13.53, 13.53, "glow", g, 160); cyl(0, 0, -1.22, -1.0, 12.7, 12.7, "glow", g, 160)
    cyl(0, 0, -1.9, -1.22, 12.4, 11.8, "plat", g, 160, .15)
    g = group("lawn", (0, 0, 0), .05, .7, "disc"); cyl(0, 0, -.02, .1, 12.5, 12.4, "lawn", g, 160, .04)
    v = []; f = []                                                  # grass blades
    while len(f) < 26000:
        x, y = R.uniform(-12.3, 12.3), R.uniform(-12.3, 12.3)
        if x*x+y*y > 12.3**2 or (-9.2 < x < 9.2 and -6.1 < y < 6.6) or -8.75 < y < -6.55 or (abs(x-1.4) < 1.05 and y < -6): continue
        a = R.uniform(0, math.tau); w = .022; h = R.uniform(.09, .19); j = len(v); c, s = math.cos(a)*w, math.sin(a)*w
        v += [(x-c, y-s, .09), (x+c, y+s, .09), (x+R.uniform(-.06, .06), y+R.uniform(-.06, .06), .1+h)]; f.append((j, j+1, j+2))
    me = bpy.data.meshes.new("blades"); me.from_pydata(v, [], f); add(me, "blade", g)

def paths():
    g = group("path", (0, -7.6, 0), 1.0, .7, "disc")
    lim = lambda y: math.sqrt(12.25**2-y*y)
    y0, y1 = -8.6, -6.7; n = 13; X = min(lim(y0), lim(y1))
    for k in range(n):                                              # frontage walkway slabs
        a, b = -X+2*X*k/n, -X+2*X*(k+1)/n; box(a+.04, b-.04, y0, y1, .06, .17, "path", g, .03)
    for u in range(3): box(-9+u*W+1.05, -9+u*W+W-1.05, -6.72, -5.98, .05, .13, "drive", g, .02)   # driveway aprons
    g = group("steps", (1.4, -10, 0), 1.35, .7)
    for k in range(4): box(.55, 2.25, -9.55-k*.78, -8.88-k*.78, .06, .18, "path", g, .05)

def cloud(n, c, s, t0):
    g = group(n, c, t0, 1.0, "float")
    for dx, dz, r in ((-1.5, -.1, .75), (-.6, .3, 1.05), (.55, .42, 1.15), (1.55, 0, .85), (0, -.2, .9)):
        blob(Vector(c)+Vector((dx, R.uniform(-.2, .2), dz))*s, r*s, "cloud", g, .05, 1.2, 4)

def pin():
    g = group("pin", (0, 0, 0), 99, .8, "icon"); bm = bmesh.new(); prof = []
    for k in range(25):                                             # teardrop profile, revolved
        a = math.pi*(.5-k/24*.80); prof.append((1.05*math.cos(a), 1.05*math.sin(a)))
    prof.append((0, -2.0)); vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i+1])) for i in range(len(vs)-1)]
    bmesh.ops.spin(bm, geom=vs+es, cent=(0, 0, 0), axis=(0, 0, 1), dvec=(0, 0, 0), angle=math.tau, steps=64)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("pin"); bm.to_mesh(me); add(me, "orange", g, smooth=True)
    for s in (-1, 1):                                               # white medallion with house glyph, both faces
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=.68, radius2=.68, depth=.4)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, s*.91, 0)) @ Matrix.Rotation(math.pi/2, 4, "X"), verts=bm.verts)
        me = bpy.data.meshes.new("med"); bm.to_mesh(me); add(me, "white", g, .03)
        pts = [(-.48, .02), (0, .46), (.48, .02), (.34, .02), (.34, -.4), (.11, -.4), (.11, -.1), (-.11, -.1), (-.11, -.4), (-.34, -.4), (-.34, .02)]
        n = len(pts); v = [(x, s*y, z) for y in (1.10, 1.17) for x, z in ((.88*q, .88*w) for q, w in pts)]
        me = bpy.data.meshes.new("glyph"); me.from_pydata(v, [], [tuple(range(n)), tuple(range(n, 2*n))[::-1]]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)])
        me.validate(); add(me, "bluei", g)

def key():
    g = group("key", (0, 0, 0), 99, .8, "icon")
    bpy.ops.mesh.primitive_torus_add(major_radius=.62, minor_radius=.2, major_segments=64, minor_segments=24, rotation=(math.pi/2, 0, 0))
    o = bpy.context.object; me = o.data; me.transform(o.matrix_basis); bpy.data.objects.remove(o); add(me, "gold", g, smooth=True)
    box(-.15, .15, -.15, .15, -2.55, -.7, "gold", g, .07); box(-.24, .24, -.2, .2, -.95, -.72, "gold", g, .06)
    box(.1, .62, -.13, .13, -2.5, -2.22, "gold", g, .06); box(.1, .5, -.13, .13, -2.02, -1.76, "gold", g, .06)

def build():
    reset(); mats(); M["bluei"] = mat("bluei", "0B5FD6", .35)
    platform(); paths()
    for i in range(3): unit(i, -9+i*W)
    [column(-9+W*k, f"unit{min(k, 2)}") for k in range(4)]
    roof()
    tree("tr1", -10.9, 3.6, 5.6, 1.35, "leafA", 1.45); tree("tr2", 10.9, 2.6, 5.2, 1.3, "leafB", 1.6)
    tree("tr3", -5.5, 9.3, 6.8, 1.7, "leafB", 1.5); tree("tr4", 4.8, 9.6, 7.2, 1.8, "leafA", 1.65); tree("tr5", -.3, 10.2, 6.6, 1.5, "leafA", 1.75)
    palm("pa1", -10.9, .2, 5.4, 1.55, -.4); palm("pa2", 10.7, -3.2, 5.0, 1.7, .4); palm("pa3", 9.2, 8.0, 7.0, 1.6, .5); palm("pa4", -9.4, 8.0, 7.2, 1.7, -.5)
    for k, (x, y, s, fl) in enumerate([(-8.4, -9.3, .9, "pink"), (-6.6, -9.9, .75, None), (-4.6, -10.6, .95, "yellow"), (-2.5, -11.1, .7, None), (-.9, -10.4, .8, "pink"),
                                       (3.6, -10.7, .9, "pink"), (5.4, -10.3, .75, None), (7.0, -9.7, .95, "yellow"), (-10.9, -3.4, .8, "pink"), (11.2, -.6, .8, "yellow")]):
        bush(f"bu{k}", x, y, s, 1.75+.07*k, fl)
    for k, x in enumerate((-9.0, -3.0, 3.0, 9.0)): lamp(f"la{k}", x, -6.3 if abs(x) > 5 else -6.35, 1.6+.15*k)
    cloud("cl1", (-12.5, 9, 11.5), 1.15, .5); cloud("cl2", (12.8, 9, 11.4), 1.0, .75)
    pin(); key()
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree       # soft sky dome (lighting + reflections only)
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc = nt.nodes.new("ShaderNodeTexCoord"); se = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], se.inputs[0]); nt.links.new(se.outputs["Z"], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
    r.color_ramp.elements[0].color = srgb("BFDcF5".upper()); r.color_ramp.elements[1].color = srgb("8FC6FF"); bg.inputs[1].default_value = .85
    s = bpy.data.lights.new("sun", "SUN"); s.energy = 3.6; s.angle = math.radians(5); s.color = (1, .95, .86); so = bpy.data.objects.new("sun", s); sc.collection.objects.link(so)
    so.rotation_euler = Vector((.62, .75, -1.0)).to_track_quat("-Z", "Y").to_euler()
    a = bpy.data.lights.new("rim", "AREA"); a.energy = 2600; a.size = 14; a.color = (.62, .82, 1); ao = bpy.data.objects.new("rim", a); sc.collection.objects.link(ao)
    ao.location = (12, 18, 15); ao.rotation_euler = (Vector((0, 0, 2))-ao.location).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co; cam.lens_unit = "FOV"
    cam.sensor_fit = "HORIZONTAL"

# ---------- animation ----------
def back(p, s=1.5):
    p = max(0, min(1, p)); return 1+(s+1)*(p-1)**3+s*(p-1)**2
def cubic(p): p = max(0, min(1, p)); return 1-(1-p)**3
def smooth(p): p = max(0, min(1, p)); return p*p*(3-2*p)

def apply(t, cfg):
    for n, g in G.items():
        o = g["o"]; k = g["kind"]; t0 = cfg.get("cues", {}).get(n, g["t0"]) if k == "icon" else g["t0"]-cfg.get("intro_skip", 0)
        p = (t-t0)/g["dur"]; vis = p > .02
        o.hide_render = not vis
        for c in o.children: c.hide_render = not vis
        if not vis: continue
        loc = g["p"].copy(); s = (1, 1, 1)
        if k == "pop": b = max(.01, back(p, 1.9)); s = (b, b, b)
        elif k == "disc": b = max(.01, back(p, .9)); s = (b, b, max(.05, cubic(p)))
        elif k == "grow": a = .55+.45*cubic(p*1.3); s = (cubic(p*1.6)*.3+.7, a, max(.01, back(p, 1.4)))
        elif k == "drop": b = max(.01, cubic(p*1.5)); s = (b, b, b); loc.z += 4.5*(1-back(p, 1.0))
        elif k == "float": b = max(.01, back(p, 1.2)); s = (b, b, b); loc.z += .28*math.sin(t*1.1+g["p"].x); loc.x += .10*(t-5)*(1 if g["p"].x < 0 else -1)
        elif k == "icon":
            c = cfg["icons"][n]; b = max(.01, back(p, 2.0))*c["scale"]; s = (b, b, b); loc = Vector(c["pos"]); loc.z += .22*math.sin((t-t0)*2.2)
            spin = c.get("yaw", 0)+math.tau*(1-cubic(p*.6))+.28*math.sin((t-t0)*1.3)
            o.rotation_euler = (0, math.radians(c.get("tilt", 0)), spin)
        o.location = loc; o.scale = s
    c = cfg["camera"]; e = smooth(t/c["dur"])*.75+.25*(t/c["dur"])
    L = lambda k: c[k][0]+(c[k][1]-c[k][0])*e
    az, el, d = math.radians(L("az")), math.radians(L("el")), L("dist"); tg = Vector(c["target"])
    co = bpy.context.scene.camera; co.location = tg+Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))*d
    co.rotation_euler = (tg-co.location).to_track_quat("-Z", "Y").to_euler(); co.data.angle = math.radians(c["hfov"])

def main(build_fn, apply_fn):
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--clip", required=True); ap.add_argument("--frames", default="0-299")
    ap.add_argument("--size", default="720x1280"); ap.add_argument("--spp", type=int, default=32); A = ap.parse_args()
    cfg = json.load(open(A.clip)); build_fn(); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = map(int, A.size.split("x")); r.film_transparent = True; r.use_persistent_data = True
    cy = sc.cycles; cy.samples = A.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 0; cy.caustics_reflective = False; cy.seed = 3
    sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = cfg.get("exposure", 0)
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.compression = 20
    os.makedirs(A.out, exist_ok=True)
    fr = [int(x) for p in A.frames.split(",") for x in (range(int(p.split("-")[0]), int(p.split("-")[1])+1) if "-" in p else [p])]
    for f in fr:
        fp = os.path.abspath(f"{A.out}/{f:04d}.png")
        if os.path.exists(fp): continue
        apply_fn(f/30, cfg); r.filepath = fp; bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    main(build, apply)
