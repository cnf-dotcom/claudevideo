"""Clip 2, "Bukan Ejen": starts on clip 1's last frame, then REN / Ejen / Broker tiles with red crosses, then Pemaju <-> Pembeli."""
import bpy, math, json, os
from mathutils import Vector, Matrix
import scene as S
from scene import mat, group, add, box, mesh, blob, G, M, back, cubic, smooth
HERE = os.path.dirname(os.path.abspath(__file__)); C1 = json.load(open(f"{HERE}/clip1/timing.json"))
FONT = None

def prism(pts, y0, y1, m, g, bevel=0):
    n = len(pts); v = [(x, y, z) for y in (y0, y1) for x, z in pts]
    return mesh("prism", v, [tuple(range(n)), tuple(range(n, 2*n))[::-1]]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)], m, g, bevel)
def rrect(cx, cz, w, h, r, n=8):
    return [(cx+sx*(w/2-r)+r*math.cos(a), cz+sz*(h/2-r)+r*math.sin(a)) for sx, sz, q in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in [math.pi/2*(q+k/n) for k in range(n+1)]]
def disc(cx, cz, r, n=48): return [(cx+r*math.cos(k/n*math.tau), cz+r*math.sin(k/n*math.tau)) for k in range(n)]
def text(s, cx, cz, size, y, m, g, depth=.1):
    global FONT
    FONT = FONT or bpy.data.fonts.load(f"{HERE}/fonts/Poppins-800.ttf")
    c = bpy.data.curves.new("txt", "FONT"); c.body = s; c.font = FONT; c.size = size; c.extrude = depth/2; c.align_x = "CENTER"; c.resolution_u = 4
    o = bpy.data.objects.new("txt", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.transform(Matrix.Translation((cx, y, cz)) @ Matrix.Rotation(math.pi/2, 4, "X")); me.materials.clear(); return add(me, m, g)
def bar(cx, cz, L, w, ang, y0, y1, m, g, bevel=.12):
    c, s = math.cos(ang), math.sin(ang); return prism([(cx+x*c-z*s, cz+x*s+z*c) for x, z in rrect(0, 0, L, w, w*.42)], y0, y1, m, g, bevel)

T = {}                                                              # tile name -> resting position
def tile(n, x, face, label, w=7.0):
    """Rounded 3D tile with a white rim, standing on a white pedestal with its label. Origin: pedestal base."""
    g = group(n, (0, 0, 0), 0, 1, "c2"); T[n] = Vector((x, -3.2, .02))
    ph = .45 if "\n" in label else 1.75
    for o in (S.cyl(0, 0, 0, ph, 3.0, 3.0, "white", g, 72, .1), S.cyl(0, 0, ph*.45, ph*.45+.1, 3.03, 3.03, "glow", g, 72)): o["ped"] = 1
    prism(rrect(0, 5.0, w, 6.6, 1.25), -.45, .45, "white", g, .1); prism(rrect(0, 5.0, w-.6, 6.0, 1.0), -.6, -.4, face, g, .05)
    lines = label.split("\n"); n = len(lines); h = 1.4*n+.72; top = 2.75      # plaque; everything is lifted 1.1 by icons()
    prism(rrect(0, top-h/2, w+.3, h, .45), -1.75, -1.3, "navy", g, .06)
    for k, s in enumerate(lines): text(s, 0, top-1.38-k*1.4, 1.62 if n > 1 else 1.75, -1.82, "white", g, .1)
    return g
def cross(n, on):
    g = group("x_"+n, (0, 0, 0), 0, 1, "c2")
    for a, d in ((math.pi/4, 0), (-math.pi/4, .05)): bar(0, 0, 5.9, 1.4, a, -.16-d, .16, "white", g); bar(0, 0, 5.4, .95, a, -.42-d, .1, "red", g)
def tick(n):
    g = group("ok_"+n, (0, 0, 0), 0, 1, "c2"); prism(disc(0, 0, 1.2), -.15, .15, "white", g, .05); prism(disc(0, 0, 1.0), -.3, -.1, "green", g, .05)
    bar(-.32, -.14, .72, .27, -math.pi/4, -.44, -.28, "white", g, .03); bar(.18, .04, 1.2, .27, math.radians(50), -.45, -.28, "white", g, .03)

HEART = [(16*math.sin(a)**3/17, (13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)+2.5)/17) for a in [k/64*math.tau for k in range(64)]]
def icons():
    M.update(red=mat("red", "E5202B", .28, coat=.6), navy=mat("navy", "0A2F73", .45), green=mat("green", "19B35A", .3, coat=.5), sky=mat("sky", "2F8FF2", .35, coat=.4),
             deep=mat("deep", "1668D8", .35, coat=.4), tan=mat("tan", "C67F3D", .5), tan2=mat("tan2", "9C5E28", .5), line=mat("line", "B9CBE3", .5), pinkr=mat("pinkr", "FF4D6D", .3, coat=.5), beam3=mat("beam3", "FFBE14", emit=.45))
    g = tile("ren", -8.2, "deep", "REN")                               # licence badge on a lanyard
    for a, x in ((1.12, -.72), (-1.12, .72)): bar(x, 7.15, 2.2, .3, -a, -.8, -.62, "yellow", g, .03)
    prism(rrect(0, 4.55, 4.5, 3.6, .4), -1.0, -.62, "white", g, .06); prism(rrect(0, 6.05, 1.1, .26, .12), -1.04, -.98, "line", g)
    text("REN", 0, 4.35, 1.75, -1.05, "deep", g, .14)
    for z, w in ((3.8, 3.3), (3.35, 2.4)): prism(rrect(0, z, w, .24, .11), -1.06, -.98, "line", g)
    g = tile("ejen", 0, "sky", "Ejen\nHartanah")                       # briefcase with a house emblem
    prism(rrect(0, 7.1, 2.0, 1.5, .4), -1.05, -.65, "tan2", g, .05); prism(rrect(0, 7.0, 1.3, 1.0, .25), -1.08, -.6, "sky", g)
    prism(rrect(0, 5.3, 4.9, 3.1, .5), -1.35, -.62, "tan", g, .1); prism(rrect(0, 5.75, 4.95, .24, .1), -1.4, -.62, "tan2", g, .02)
    house(0, 5.2, 1.35, -1.6, -1.35, "white", g)
    g = tile("broker", 8.2, "deep", "Broker\nHartanah")                # contract and commission coin
    prism(rrect(-.55, 5.8, 3.3, 4.2, .35), -.95, -.62, "white", g, .05)
    for k, w in enumerate((2.3, 2.3, 1.7, 1.2)): prism(rrect(-.55-(2.3-w)/2, 7.2-k*.55, w, .22, .1), -1.0, -.93, "line", g)
    prism(disc(1.15, 5.0, 1.5), -1.4, -.85, "gold", g, .1); prism(disc(1.15, 5.0, 1.2), -1.46, -1.38, "yellow", g, .02); text("%", 1.15, 4.42, 1.7, -1.52, "navy", g, .14)
    for n in ("ren", "ejen", "broker"): cross(n, n)
    g = tile("pemaju", -7.8, "deep", "Pemaju")                         # building and tower crane
    box(-2.3, .1, -1.25, -.62, 2.35, 6.9, "white", g, .05); box(.1, 1.5, -1.05, -.62, 2.35, 5.2, "line", g, .05)
    for k in range(5):
        for q in range(3): box(-2.0+q*.68, -1.58+q*.68, -1.32, -1.2, 2.85+k*.8, 3.3+k*.8, "sky", g, .01)
    for k in range(3): box(.42, 1.2, -1.12, -1.0, 2.8+k*.8, 3.15+k*.8, "sky", g, .01)
    box(1.75, 2.05, -1.1, -.8, 2.35, 7.6, "yellow", g, .03); box(-1.7, 2.75, -1.1, -.8, 7.1, 7.36, "yellow", g, .03); box(2.3, 2.75, -1.2, -.75, 6.7, 7.12, "steel", g, .03)
    bar(.75, 7.42, 2.3, .09, .28, -1.0, -.9, "yellow", g, 0); box(-1.2, -1.14, -.98, -.92, 6.95, 7.1, "steel", g, 0)
    g = tile("pembeli", 7.8, "sky", "Pembeli")                         # home with a heart
    house(0, 4.75, 2.5, -1.15, -.62, "white", g, .06); prism([(x*1.0, 4.35+z*1.0) for x, z in HEART], -1.42, -1.1, "pinkr", g, .06)
    for n in ("pemaju", "pembeli"): tick(n)
    for n in ("ren", "ejen", "broker", "pemaju", "pembeli"):          # lift tile, glyph and plaque above the pedestal
        for o in G[n]["o"].children:
            if not o.get("ped"): o.data.transform(Matrix.Translation((0, 0, 1.1)))
    N = 15                                                          # direct link: dashed arc with arrowheads at both ends
    for k in range(N):
        g = group(f"arc{k}", (0, 0, 0), 0, 1, "c2"); a, b = arc((k+.18)/N), arc((k+.82)/N); an = math.atan2(b.z-a.z, b.x-a.x)
        T[f"arc{k}"] = (a+b)/2
        if k in (0, N-1):
            q = an+(math.pi if k == 0 else 0); c, s = math.cos(q), math.sin(q)
            prism([(x*c-z*s, x*s+z*c) for x, z in ((.85, 0), (-.55, .85), (-.25, 0), (-.55, -.85))], -.22, .22, "beam3", g, .05)
        else: bar(0, 0, (b-a).length, .42, an, -.2, .2, "beam3", g, .06)
def arc(u): return Vector((-6.2+12.4*u, -3.3, 10.0+2.4*math.sin(math.pi*u)))
def house(cx, cz, r, y0, y1, m, g, bevel=.02):
    prism([(cx+x*r, cz+z*r) for x, z in ((-1.02, .12), (0, 1.02), (1.02, .12), (.72, .12), (.72, -.85), (-.72, -.85), (-.72, .12))], y0, y1, m, g, bevel)

ESTATE = None
def build():
    global ESTATE
    S.build(); icons(); ESTATE = bpy.data.objects.new("estate", None); bpy.context.scene.collection.objects.link(ESTATE)
    for n, g in G.items():
        if g["kind"] in ("pop", "grow", "drop") or n in ("lawn", "path"): g["o"].parent = ESTATE

def inback(p): p = max(0, min(1, p)); return 1-(2.4*p**3-1.4*p*p)
def show(n, loc, s, rot=(0, 0, 0)):
    o = G[n]["o"]; vis = s > .015; o.hide_render = not vis
    for c in o.children: c.hide_render = not vis
    o.location = loc; o.scale = (s, s, s); o.rotation_euler = rot

def apply(t, cfg):
    S.apply(t+10, C1); q = cfg["cues"]                              # clip 1's world carries straight on
    mini = max(0, back((t-q["house"])/.7, 1.5))*.46 if t > q["house"] else 0
    s = max(0, inback(t/.6)) if t < 1 else mini; ESTATE.scale = (max(s, .001),)*3; ESTATE.location = (0, 0, 0) if t < 1 else (0, -5.2, .03)
    for n, g in G.items():
        if g["o"].parent != ESTATE: continue
        vis = s > .015 and (t < 1 or n == "roof" or n.startswith("unit")); g["o"].hide_render = not vis
        for c in g["o"].children:
            c.hide_render = not vis
            if c.type == "LIGHT": c.data.energy = 85*s*s
    for n in ("pin", "key"):
        k = max(0, inback((t-.05)/.4)); G[n]["o"].scale = tuple(x*k for x in G[n]["o"].scale)
        if k < .02: show(n, (0, 0, 0), 0)
    out = q["out"]
    for i, n in enumerate(("ren", "ejen", "broker")):
        a = back((t-q[n+"_in"])/.6, 1.6) if t > q[n+"_in"] else 0; e = inback((t-out-i*.07)/.4); hit = t-q[n+"_x"]
        shake = math.sin(hit*38)*.11*math.exp(-hit*7) if hit > 0 else 0
        p = T[n]+Vector((0, 0, .1*math.sin(t*2+i))) ; show(n, p, max(0, a*max(0, e)), (0, shake, .09*math.sin(t*1.4+i)))
        z = 2.3-1.3*cubic(hit/.22) if hit > 0 else 0
        show("x_"+n, p+Vector((0, -2.3, 6.55)), max(0, z*max(0, e)) if hit > 0 else 0, (0, shake, 0))
    for i, n in enumerate(("pemaju", "pembeli")):
        a = back((t-q[n])/.65, 1.6) if t > q[n] else 0; p = T[n]+Vector((0, 0, .1*math.sin(t*2+i*2))); yaw = (.14 if n == "pemaju" else -.14)+math.tau*.5*(1-cubic((t-q[n])/.7))*(-1 if i else 1)*.5
        show(n, p, a, (0, 0, yaw)); h = t-q["link"]-.65-.1*i
        show("ok_"+n, p+Vector((-2.6 if i == 0 else 2.6, -1.3, 9.2)), back(h/.45, 2.2) if h > 0 else 0)
    N = 15
    for k in range(N):
        h = t-q["link"]-.045*k; pulse = 1+.16*max(0, math.sin((t-q["link"])*6-k*.6)) if h > .5 else 1
        show(f"arc{k}", T[f"arc{k}"], back(h/.3, 2)*pulse if h > 0 else 0)
    h = t-q["key"]                                                  # the key travels straight from developer to buyer
    if h > 0: show("key", arc(.06+.76*smooth(h/1.5))+Vector((0, -1.3, 2.3+.12*math.sin(t*2.4))), .95*back(h/.35, 1.6), (0, math.radians(28), .25*math.sin(t*1.6)))
    c = cfg["camera"]; e = smooth(t/1.3); f = smooth((t-1.3)/(c["dur"]-1.3)); a0 = C1["camera"]
    L = lambda k: (a0[k][1]+(c[k][0]-a0[k][1])*e)+(c[k][1]-c[k][0])*f
    az, el, d = math.radians(L("az")), math.radians(L("el")), L("dist"); tg = Vector(a0["target"]).lerp(Vector(c["target"]), e)
    co = bpy.context.scene.camera; co.location = tg+Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))*d
    co.rotation_euler = (tg-co.location).to_track_quat("-Z", "Y").to_euler()

if __name__ == "__main__": S.main(build, apply)
