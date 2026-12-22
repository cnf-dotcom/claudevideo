"""Make a storyboard sheet from rendered stills: python3 storyboard.py <stills_dir> <out.png>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
d, out = sys.argv[1], sys.argv[2]
fs = sorted(os.listdir(d), key=lambda f: float(f[6:-4]))
labels = ["0-4s Pembuka", "4-8s Harga", "8-10s Porch", "10-12s Ruang tamu", "12-14s 3 Bilik", "14-16s Bilik",
          "16-18s Dapur", "18-20s 2 Bilik air", "20-22s Persekitaran", "22-24s Freehold", "24-26s Lokasi", "26-32s Hubungi"]
tw, th, cols, pad, lh = 360, 640, 6, 16, 50
rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + lh + pad) + pad), (18, 22, 45))
font = ImageFont.truetype("fonts/Montserrat-700.ttf", 24)
dr = ImageDraw.Draw(sheet)
for k, f in enumerate(fs):
    im = Image.open(os.path.join(d, f)).convert("RGB").resize((tw, th), Image.LANCZOS)
    x, y = pad + (k % cols) * (tw + pad), pad + (k // cols) * (th + lh + pad)
    sheet.paste(im, (x, y + lh))
    dr.text((x + 4, y + 12), f"{k+1}. {labels[k]}", fill=(255, 210, 63), font=font)
sheet.save(out); print(out, sheet.size)
