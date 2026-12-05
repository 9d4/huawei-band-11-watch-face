#!/usr/bin/env python3
"""python3 build_neon.py [--month-code N]  ->  dist/neon.hwt"""
import argparse, io, os
from PIL import Image
from hwface import design, neon, preview
from hwface.hwt import Picture, parse_bin, write_hwt

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="dist")
ap.add_argument("--month-code", type=int, default=None, help="valueType of the localized month text (from Huawei's value table)")
ap.add_argument("--name", default="neon")
ap.add_argument("--weekday-code", type=int, default=None, help="enum value code of the weekday (Mon=1..Sun=7 or Sun=0..Sat=6)")
ap.add_argument("--no-aod", action="store_true")
ap.add_argument("--label", default=None, help="text above the dial (default ヂィマンダ); --label '' for none")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
design.CY = neon.CY  # preview rotates hands around design.CX/CY
label = neon.NAME if a.label is None else a.label
layout, pics, layers, layers_aod = neon.build(aod=not a.no_aod, month_code=a.month_code, weekday_code=a.weekday_code, name=label)
face = preview.render(layers, pics)
face.save(f"{a.out}/neon-preview.png")
if layers_aod:
    preview.render(layers_aod, pics).save(f"{a.out}/neon-aod-preview.png")
def jpeg(img, size):
    o = io.BytesIO(); img.convert("RGB").resize(size, Image.LANCZOS).save(o, "JPEG", quality=88); return o.getvalue()
path = f"{a.out}/neon.hwt"
b = write_hwt(path, layout, [Picture.from_rgba(i.width, i.height, i.convert("RGBA").tobytes()) for i in pics],
              title="Neon Roman", author="hwtface", screen="HWHD14", version="1.0.0",
              cover=jpeg(face, (506, 853)), icon=jpeg(face, (206, 347)))
l2, p2 = parse_bin(b)
assert l2 == layout and len(p2) == len(pics)
print(path, os.path.getsize(path), "bytes,", len(pics), "pictures")
