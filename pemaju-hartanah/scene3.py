"""Clip 3, "Harga Pemaju": starts on clip 2's last frame; the terrace row grows back to full size, then key, checkmark and price tag pop up."""
import bpy, math, json, os
from mathutils import Vector
import scene as S, scene2 as S2
from scene import mat, group, mesh, G, M, back, cubic, smooth
from scene2 import prism, rrect, disc, text, bar, show, inback, HERE
C2 = json.load(open(f"{HERE}/clip2/timing.json"))
LZ = float(os.environ.get("LZ", "1"))                             # lawn height factor; .9 keeps the lawn below the driveway while it pops in
STARS = [(-4.6, 13.6, .55), (4.7, 13.2, .45), (-4.9, 9.3, .4), (5.0, 9.6, .5), (-9.6, 11.6, .4), (9.9, 11.4, .45), (-6.0, 6.9, .3), (6.6, 6.6, .32)]

def build():
    S2.build(); M.update(tag=mat("tag", "FFC21F", .3, coat=.5), tag2=mat("tag2", "FF9F1A", .35, coat=.4), star=mat("star", "FFF3B8", emit=1.4))
    S2.tick("hero"); g = group("tag", (0, 0, 0), 0, 1, "c2")         # origin = eyelet, so the tag swings from its string
    shape = lambda k: [(-3.7*k, -6.1+(1-k)*3), (3.7*k, -6.1+(1-k)*3), (3.7*k, -1.55-(1-k)*.6), (1.35*k, .75-(1-k)*.6), (-1.35*k, .75-(1-k)*.6), (-3.7*k, -1.55-(1-k)*.6)]
    prism(shape(1), -.28, .28, "white", g, .16); prism(shape(.93), -.42, -.2, "tag", g, .08)
    prism(disc(0, -.15, .62), -.5, -.3, "tag2", g, .04); prism(disc(0, -.15, .34), -.56, -.44, "navy", g, .02)
    text("HARGA", 0, -3.3, 2.05, -.5, "navy", g, .14); text("PEMAJU", 0, -5.35, 1.9, -.5, "navy", g, .14)
    prism(rrect(0, -3.68, 5.8, .13, .06), -.47, -.4, "tag2", g)
    for sx in (-1, 1): bar(sx*.42, .75, 2.1, .13, math.pi/2-sx*.45, -.52, -.4, "white", g, .02)
    for n in ("tag", "ok_hero", "key"):                             # floating icons cast no shadow on the roof
        for o in G[n]["o"].children: o.visible_shadow = False
    for k in range(len(STARS)):
        g = group(f"star{k}", (0, 0, 0), 0, 1, "c2"); prism([(r*math.cos(a), r*math.sin(a)) for a, r in [(i*math.pi/4, 1 if i % 2 == 0 else .3) for i in range(8)]], -.08, .08, "star", g)

def pop(t, t0, d=.7, s=1.8): return back((t-t0)/d, s) if t > t0 else 0
def apply(t, cfg):
    S2.apply(t+10, C2); q = cfg["cues"]
    old = ["pemaju", "pembeli", "ok_pemaju", "ok_pembeli"]+[f"arc{k}" for k in range(15)]+(["key"] if t < q["key"] else [])
    for i, n in enumerate(old):                                     # clip 2's icons leave
        k = max(0, inback((t-.03-.015*i)/.38)); o = G[n]["o"]; o.scale = tuple(x*k for x in o.scale)
        if k < .02: show(n, (0, 0, 0), 0)
    e = back((t-.2)/1.0, 1.1) if t > .2 else 0; s = .46+(.93-.46)*e  # terrace row returns to full size
    S2.ESTATE.scale = (s,)*3; S2.ESTATE.location = Vector((0, -5.2, .03)).lerp(Vector((0, .2, .02)), cubic((t-.2)/.8))
    for n, g in G.items():
        o = g["o"]
        if o.parent != S2.ESTATE: continue
        house = n == "roof" or n.startswith("unit"); k = 1 if house else pop(t, .45 if n == "lawn" else .75 if n == "path" else .85+.35*(g["t0"]-1.3), .6, .8 if n in ("lawn", "path") else 1.7)
        o.hide_render = k < .02
        if not house: o.scale = (max(k, .001),)*3
        if n == "lawn": o.scale.z = min(k, 1)*LZ
        for c in o.children:
            c.hide_render = k < .02
            if c.type == "LIGHT": c.data.energy = 85*s*s
    if t >= q["key"]:
        h = t-q["key"]; show("key", Vector((-8.2, -4.5, 11.6+.18*math.sin(h*2.1))), 1.5*pop(t, q["key"]), (0, math.radians(24), .3+math.tau*(1-cubic(h*.8))+.3*math.sin(h*1.4)))
    h = t-q["check"]; show("ok_hero", Vector((8.3, -4.5, 9.9+.18*math.sin(h*2+1))), 2.05*pop(t, q["check"], .7, 2.2), (0, 0, -.2+math.pi*(1-cubic(h*1.1))*(h > 0)+.16*math.sin(h*1.5)))
    h = t-q["tag"]; sw = .42*math.exp(-h*1.1)*math.cos(h*5.2)+.05*math.sin(h*2.0) if h > 0 else 0
    show("tag", Vector((0, -5.2, 14.2)), 1.12*pop(t, q["tag"], .6, 1.7)*(1+.05*max(0, math.sin((h-1.1)*4))*(h > 1.1)), (0, sw, .10*math.sin(h*1.7)))
    for k, (x, z, r) in enumerate(STARS):
        h = t-q["tag"]-.25-.09*k; show(f"star{k}", Vector((x, -5.0, z)), r*pop(t, q["tag"]+.25+.09*k, .5)*(.65+.35*math.sin(h*4+k*1.7)) if h > 0 else 0, (0, h*.7, 0))
    c = cfg["camera"]; p = C2["camera"]; e = smooth(t/1.5); f = smooth((t-1.5)/(c["dur"]-1.5))
    L = lambda k: p[k][1]+(c[k][0]-p[k][1])*e+(c[k][1]-c[k][0])*f
    az, el, d = math.radians(L("az")), math.radians(L("el")), L("dist"); tg = Vector(p["target"]).lerp(Vector(c["target"]), e)
    co = bpy.context.scene.camera; co.location = tg+Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))*d
    co.rotation_euler = (tg-co.location).to_track_quat("-Z", "Y").to_euler()

if __name__ == "__main__": S.main(build, apply)
