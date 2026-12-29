"""Clip 4, "Hubungi Kami": starts on clip 3's last frame; phone and generic message bubble pop up, then a clean close on house + key."""
import bpy, math, json
from mathutils import Vector
import scene as S, scene2 as S2, scene3 as S3
from scene import mat, group, G, M, cubic, smooth
from scene2 import prism, rrect, disc, bar, show, inback, house, HERE
from scene3 import pop, STARS
C3 = json.load(open(f"{HERE}/clip3/timing.json"))

def build():
    S3.build(); M.update(body=mat("body", "1B2330", .3, .3, coat=.5), scr=mat("scr", "EAF4FF", .35, coat=.4), msg=mat("msg", "22C15E", .28, coat=.6), chat=mat("chat", "BFE9CE", .5))
    g = group("phone", (0, 0, 0), 0, 1, "c2")                         # smartphone showing a blank chat (no names, no numbers)
    prism(rrect(0, 0, 4.5, 8.4, .75), -.3, .3, "body", g, .1); prism(rrect(0, 0, 4.0, 7.9, .55), -.36, -.28, "scr", g)
    prism(rrect(0, 3.55, 1.2, .26, .12), -.4, -.34, "body", g); prism(rrect(0, 2.55, 4.0, 1.0, .05), -.42, -.33, "deep", g)
    prism(disc(-1.45, 2.55, .34), -.47, -.4, "white", g); house(-1.45, 2.54, .22, -.5, -.46, "deep", g, 0); prism(rrect(.15, 2.55, 1.9, .24, .11), -.46, -.4, "white", g)
    def bubble(cx, cz, w, h, m, lines):
        prism(rrect(cx, cz, w, h, .28), -.46, -.34, m, g, .02)
        for k, l in enumerate(lines): prism(rrect(cx-w/2+.3+l/2, cz+h/2-.36-k*.4, l, .17, .08), -.5, -.45, "line" if m == "white" else "white", g)
    prism(rrect(-.35, .75, 2.9, 1.9, .28), -.46, -.34, "white", g, .02); house(-.35, .75, .72, -.54, -.45, "deep", g, .02)
    bubble(-.5, -1.0, 2.6, .98, "white", (2.0, 1.3)); bubble(.55, -2.3, 2.5, .98, "msg", (1.9, 1.2)); prism(rrect(-.25, -3.4, 3.1, .5, .24), -.44, -.34, "white", g); prism(disc(1.62, -3.4, .26), -.48, -.38, "msg", g)
    g = group("msg", (0, 0, 0), 0, 1, "c2")                           # generic speech bubble with three dots
    body = rrect(0, 0, 5.0, 3.9, 1.35, 12); tail = [(-1.9, -1.2), (-2.05, -2.85), (-.35, -1.8)]
    prism([(x*1.1, z*1.12) for x, z in body], -.2, .3, "white", g, .1); prism([(-1.95, -1.0), (-2.4, -3.3), (0, -2.0)], -.19, .28, "white", g, .05)
    prism(body, -.42, .1, "msg", g, .12); prism(tail, -.41, .1, "msg", g, .05)
    for x in (-1.25, 0, 1.25): prism(disc(x, 0, .42), -.58, -.38, "white", g, .05)
    for n in ("phone", "msg"):
        for o in G[n]["o"].children: o.visible_shadow = False

def apply(t, cfg):
    S3.apply(t+10, C3); q = cfg["cues"]
    def fade(n, k):
        o = G[n]["o"]; o.scale = tuple(x*k for x in o.scale)
        if k < .02: show(n, (0, 0, 0), 0)
    for i, n in enumerate(("tag", "ok_hero")): fade(n, max(0, inback((t-.05-.08*i)/.45)))
    end = q["end"]; m = smooth((t-end)/1.1); o = G["key"]["o"]           # key glides to centre for the closing shot
    o.location = o.location.lerp(Vector((0, -4.5, 11.9+.2*math.sin(t*1.8))), m); o.scale = tuple(x*(1+.45*m) for x in o.scale)
    if t > end: o.rotation_euler = (0, math.radians(24+14*m), o.rotation_euler[2]*(1-m)+m*.35*math.sin((t-end)*1.5)+math.tau*smooth((t-end)/1.3))
    for i, (n, p, s, yaw) in enumerate((("phone", (0, -5.2, 10.1), .98, .16), ("msg", (7.7, -4.8, 11.2), 1.0, -.16))):
        h = t-q[n]; k = pop(t, q[n], .7, 1.7)*max(0, inback((t-end-.1*i)/.45))
        wob = .13*math.exp(-h*1.6)*math.sin(h*16) if n == "msg" and h > 0 else 0
        show(n, Vector(p)+Vector((0, 0, .16*math.sin(t*2+i*1.5))), max(0, k*s), (0, wob+(-.05 if i == 0 else 0), yaw+math.pi*(1-cubic(h*1.2))*(h > 0)*(1 if i else -1)+.08*math.sin(t*1.6+i)))
    for k, (x, z, r) in enumerate(STARS):
        n = f"star{k}"; a = max(0, inback((t-.05)/.35)) if t < end else pop(t, end+.7+.08*k, .5); fade(n, a)
        if t > end and a > .02: G[n]["o"].location = (x*.78, -5.0, 11.4+(z-10.5)*.75)
    c = cfg["camera"]; p = C3["camera"]; e = smooth(t/1.6); f = smooth(t/c["dur"])
    L = lambda k: p[k][1]+(c[k][0]-p[k][1])*e+(c[k][1]-c[k][0])*f
    az, el, d = math.radians(L("az")), math.radians(L("el")), L("dist"); tg = Vector(p["target"]).lerp(Vector(c["target"]), e)
    co = bpy.context.scene.camera; co.location = tg+Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))*d
    co.rotation_euler = (tg-co.location).to_track_quat("-Z", "Y").to_euler()

if __name__ == "__main__": S.main(build, apply)
