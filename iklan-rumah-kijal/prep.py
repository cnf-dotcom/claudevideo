"""Upscale the portrait photos to 1440x1920 (cover height of a 1080x1920 frame) with Lanczos + light sharpening."""
from PIL import Image, ImageFilter, ImageEnhance
import os
os.makedirs("assets/hd", exist_ok=True)
for f in sorted(os.listdir("assets/photos")):
    im = Image.open(f"assets/photos/{f}").convert("RGB")
    w, h = im.size
    s = 1920 / h if h > w else 1620 / h
    im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im = ImageEnhance.Color(im).enhance(1.12)       # a touch more vivid for social
    im = ImageEnhance.Contrast(im).enhance(1.04)
    im.save(f"assets/hd/{f}", quality=94)
    print(f, im.size)
