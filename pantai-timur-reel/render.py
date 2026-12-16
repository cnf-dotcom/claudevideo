import os, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('OUT', D + '/frames.mp4')
W, H, FPS, DUR = 1080, 1920, 30, 8.0
N = int(FPS * DUR)
VO_OFFSET = 0.4

BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'

img = lambda n: D + '/img/' + n
petronas = img('Petronas_Towers_at_night_Kuala_Lumpur_20250818_1930_1552_jpg.jpg')
have_petronas = os.path.exists(petronas) and os.path.getsize(petronas) > 0

# scene: (start, end, file, zoom_from, zoom_to, pan (fx0,fy0)->(fx1,fy1) focus as fraction of source, enhance)
S = []
if have_petronas:
    S.append((0.0, 1.6, petronas, 1.00, 1.10, (0.5, 0.45), (0.5, 0.40)))
    S.append((1.6, 2.9, img('Kuala_Lumpur_Malaysia_Skyline_01_jpg.jpg'), 1.15, 1.00, (0.62, 0.62), (0.58, 0.62)))
else:
    S.append((0.0, 1.72, img('Kuala_Lumpur_Malaysia_Skyline_01_jpg.jpg'), 1.00, 1.10, (0.62, 0.62), (0.60, 0.62)))
    S.append((1.72, 2.9, img('Kuala_Lumpur_Malaysia_Skyline_01_jpg.jpg'), 1.75, 1.90, (0.70, 0.62), (0.69, 0.60)))
S += [
    (2.9, 3.6, img('Cherating_Malaysia_Cherating_Beach_jpg.jpg'), 1.12, 1.02, (0.30, 0.5), (0.36, 0.5)),
    (3.6, 5.3, img('Kuala_Terengganu_drawbridge_at_sunrise_May_2024_jpg.jpg'), 1.00, 1.10, (0.63, 0.55), (0.63, 0.50)),
    (5.3, 6.7, img('Cherating_ECRL_Station_in_December_2026_jpg.jpg'), 1.10, 1.00, (0.40, 0.45), (0.48, 0.45)),
    (6.7, 8.0, img('Cherating_Malaysia_Cherating_Beach_after_sunset_jpg.jpg'), 1.00, 1.08, (0.62, 0.62), (0.66, 0.60)),
]

# Word timings from the HeyGen voiceover (seconds in the audio file)
WORDS = [('Semua', .299, .640), ('orang', .683, .768), ('cakap', .811, 1.067), ('pasal', 1.109, 1.323),
         ('hartanah', 1.365, 1.792), ('KL.', 1.824, 2.027), ('Tapi', 2.517, 2.731), ('dah', 2.773, 2.901),
         ('tengok', 2.944, 3.157), ('Pantai', 3.2, 3.413), ('Timur?', 3.456, 3.712)]
WORDS = [(w, a + VO_OFFSET, b + VO_OFFSET) for w, a, b in WORDS]
CHUNKS = [(0, 4), (4, 6), (6, 9), (9, 11)]  # word index ranges
CHUNK_HOLD = [None, 2.9, None, 4.9]  # chunk end time overrides (end of last word + hold)
TITLE_T = WORDS[9][1]  # "Pantai"

_cache = {}
def load(path):
    if path not in _cache:
        im = Image.open(path).convert('RGB')
        im = ImageEnhance.Color(im).enhance(1.12)
        im = ImageEnhance.Contrast(im).enhance(1.06)
        if 'after_sunset' in path: im = ImageEnhance.Brightness(im).enhance(1.5)
        _cache[path] = im
    return _cache[path]

def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, t)))

def frame_for(scene, t):
    s0, s1, path, z0, z1, f0, f1 = scene
    p = ease((t - s0) / (s1 - s0))
    im = load(path)
    iw, ih = im.size
    base = max(W / iw, H / ih)  # cover
    z = base * (z0 + (z1 - z0) * p)
    cw, ch = W / z, H / z
    fx = f0[0] + (f1[0] - f0[0]) * p
    fy = f0[1] + (f1[1] - f0[1]) * p
    cx = min(max(fx * iw, cw / 2), iw - cw / 2)
    cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return im.resize((W, H), Image.BICUBIC, box=box)

# legibility gradients (top for title, lower-middle for subtitles)
grad = Image.new('L', (1, H))
for y in range(H):
    top = max(0, 1 - y / 760) ** 1.6 * 150
    yy = (y - 1330) / 330
    mid = max(0, 1 - yy * yy) * 110
    bot = max(0, (y - 1500) / 420) ** 1.5 * 90
    grad.putpixel((0, y), int(min(255, top + mid + bot)))
grad = grad.resize((W, H))
shade = Image.new('RGB', (W, H), (0, 0, 0))

def text_layer(size):
    return Image.new('RGBA', size, (0, 0, 0, 0))

def fit(text, maxw, start):
    sz = start
    while ImageFont.truetype(BLACK, sz).getlength(text) + 14 > maxw: sz -= 2
    return ImageFont.truetype(BLACK, sz)
f_title2 = fit('PANTAI TIMUR?', 950, 160)
f_title = ImageFont.truetype(BLACK, int(f_title2.size * 0.82))
f_sub = ImageFont.truetype(XB, 74)

def draw_title(canvas, t):
    dt = t - TITLE_T
    if dt < 0:
        return
    # pop-in: scale 1.35 -> 1.0 over 0.18s with overshoot, alpha in 0.08s
    k = min(1, dt / 0.22)
    scale = 1 + 0.35 * (1 - k) ** 3 - 0.04 * math.sin(math.pi * k) * (k < 1)
    alpha = min(1, dt / 0.08)
    lay = text_layer((W, 520))
    d = ImageDraw.Draw(lay)
    lines = [('KENAPA', f_title, 60), ('PANTAI TIMUR?', f_title2, 60 + int(f_title.size*1.12))]
    for s, f, y in lines:
        tw = d.textlength(s, font=f)
        # shadow
        d.text(((W - tw) / 2 + 6, y + 8), s, font=f, fill=(0, 0, 0, 150))
        d.text(((W - tw) / 2, y), s, font=f, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
    # yellow underline bar under second line
    bar_w = int(d.textlength('PANTAI TIMUR?', font=f_title2) * min(1, max(0, (dt - 0.12) / 0.25)))
    if bar_w > 0:
        by = 60 + int(f_title.size*1.12) + int(f_title2.size*1.08)
        d.rounded_rectangle(((W - bar_w) / 2, by, (W + bar_w) / 2, by + 20), radius=11, fill=(255, 212, 0, 255))
    if scale != 1:
        nw, nh = int(W * scale), int(520 * scale)
        lay = lay.resize((nw, nh), Image.BICUBIC)
    if alpha < 1:
        a = lay.getchannel('A').point(lambda v: int(v * alpha))
        lay.putalpha(a)
    cx, cy = W // 2, 230 + 260
    canvas.alpha_composite(lay, (cx - lay.width // 2, cy - lay.height // 2))

def draw_sub(canvas, t):
    for ci, (a, b) in enumerate(CHUNKS):
        start = WORDS[a][1] - 0.05
        end = CHUNK_HOLD[ci] or WORDS[b - 1][2] + 0.25
        if ci + 1 < len(CHUNKS): end = min(end, WORDS[CHUNKS[ci + 1][0]][1] - 0.05)
        if start <= t < end:
            words = WORDS[a:b]
            lay = text_layer((W, 300))
            d = ImageDraw.Draw(lay)
            sp = d.textlength(' ', font=f_sub)
            widths = [d.textlength(w[0], font=f_sub) for w in words]
            # wrap to max width 940
            lines, cur, cw = [], [], 0
            for i, wd in enumerate(widths):
                if cur and cw + sp + wd > 1010:
                    lines.append(cur); cur, cw = [], 0
                cw = cw + (sp if cur else 0) + wd; cur.append(i)
            lines.append(cur)
            y = 20
            for ln in lines:
                lw = sum(widths[i] for i in ln) + sp * (len(ln) - 1)
                x = (W - lw) / 2
                for i in ln:
                    w, ws, we = words[i]
                    nxt = words[i + 1][1] if i + 1 < len(words) else we + 0.35
                    col = (255, 212, 0, 255) if (ws - 0.03 <= t < nxt - 0.03) else (255, 255, 255, 255)
                    d.text((x + 4, y + 6), w, font=f_sub, fill=(0, 0, 0, 140))
                    d.text((x, y), w, font=f_sub, fill=col, stroke_width=6, stroke_fill=(0, 0, 0, 255))
                    x += widths[i] + sp
                y += 104
            # pop on chunk start
            k = min(1, (t - start) / 0.12)
            sc = 0.85 + 0.15 * k
            if sc != 1:
                lay = lay.resize((int(W * sc), int(300 * sc)), Image.BICUBIC)
            canvas.alpha_composite(lay, (W // 2 - lay.width // 2, 1300 - lay.height // 2 + 40))
            return

XF = 0.12  # crossfade seconds
def render(t):
    cur = [s for s in S if s[0] <= t < s[1]] or [S[-1]]
    sc = cur[0]
    fr = frame_for(sc, t)
    # crossfade from previous scene at the start of each scene (except first)
    idx = S.index(sc)
    if idx > 0 and t - sc[0] < XF:
        prev = frame_for(S[idx - 1], t)
        fr = Image.blend(prev, fr, (t - sc[0]) / XF)
    # white flash for the "Tapi" whip into the East Coast
    if 2.9 <= t < 3.05:
        fr = Image.blend(fr, Image.new('RGB', (W, H), 'white'), 0.7 * (1 - (t - 2.9) / 0.15))
    # subtle punch-zoom on title hit
    fr = Image.composite(shade, fr, grad)
    can = fr.convert('RGBA')
    draw_title(can, t)
    draw_sub(can, t)
    # fade in from black at very start, short
    out = can.convert('RGB')
    if t < 0.15:
        out = Image.blend(Image.new('RGB', (W, H)), out, t / 0.15)
    return out

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:  # stills
        for ts in sys.argv[1:]:
            render(float(ts)).save(f'{D}/still_{ts}.jpg', quality=88)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    for i in range(N):
        p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('ok', OUT, 'petronas' if have_petronas else 'no-petronas')
