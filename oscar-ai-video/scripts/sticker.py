#!/usr/bin/env python3
"""Crop all pose PNGs to one shared box and add a white sticker outline + soft shadow.
Usage: python3 sticker.py <rawDir> <outDir>"""
import glob, os, sys
from PIL import Image, ImageFilter
src = sys.argv[1] if len(sys.argv) > 1 else "character_raw"
dst = sys.argv[2] if len(sys.argv) > 2 else "character"
os.makedirs(dst, exist_ok=True)
ims = {f: Image.open(f).convert("RGBA") for f in sorted(glob.glob(os.path.join(src, "*.png")))}
bb = None
for im in ims.values():
    b = im.getchannel("A").getbbox()
    bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
pad = 24
for f, im in ims.items():
    im = im.crop((bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad))
    a = im.getchannel("A").point(lambda v: 255 if v > 20 else 0)
    o = a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))
    white = Image.new("RGBA", im.size, (255, 255, 255, 0)); white.putalpha(o)
    sh = Image.new("RGBA", im.size, (60, 40, 20, 0)); sh.putalpha(o.point(lambda v: v * 0.22).filter(ImageFilter.GaussianBlur(8)))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (4, 8)); out.alpha_composite(white); out.alpha_composite(im)
    out.save(os.path.join(dst, os.path.basename(f)))
print("stickers ->", dst, out.size)
