#!/usr/bin/env python3
"""Probe: today's day (code 17) under different align/defaults settings."""
import io, os
from PIL import Image, ImageDraw, ImageFont
from hwface import design, neon, proto
from hwface.hwt import Picture, write_hwt
W, H = 286, 482
bg = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(bg)
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 14)
pics = design.Pictures()
dc = (12, 30)
digits = [pics.add(neon.cell(str(i), dc)) for i in range(10)]
blank = pics.add(Image.new("RGBA", dc, (0, 0, 0, 0)))
D0, BL = digits[0], blank
variants = [
    ("A0 (0,_)", 0, (D0, BL)), ("A1 (0,_)", 1, (D0, BL)), ("A2 (0,_)", 2, (D0, BL)), ("A3 (0,_)", 3, (D0, BL)),
    ("A2 (0,0)", 2, (D0, D0)), ("A2 (_,0)", 2, (BL, D0)), ("A2 (0)", 2, (D0,)), ("A2 ()", 2, ()),
    ("A0 (0,0)", 0, (D0, D0)), ("A0 ()", 0, ()), ("A1 (0,0)", 1, (D0, D0)), ("A2 (_,_)", 2, (BL, BL)),
]
layers = []
X = 150
for i, (name, al, defs) in enumerate(variants):
    y = 14 + i * 37
    d.text((6, y + 8), name, font=lab, fill=(255, 190, 60, 255))
    d.rectangle([X - 3, y, X - 2, y + 30], fill=(120, 120, 120, 255))
    d.rectangle([X + 2 * dc[0] + 1, y, X + 2 * dc[0] + 2, y + 30], fill=(120, 120, 120, 255))
    layers.append({"kind": "number", "images": digits, "defaults": defs, "x": X, "y": y, "align": al, "source": 17})
b = pics.add(bg)
layout = proto.layout([proto.group(0, layers=[{"kind": "image", "image": b, "x": 0, "y": 0}]), proto.group(2, layers=layers)], title_en="Align", screen_size="286x482")
def jpeg(img, size):
    o = io.BytesIO(); img.convert("RGB").resize(size, Image.LANCZOS).save(o, "JPEG", quality=88); return o.getvalue()
os.makedirs("dist", exist_ok=True)
write_hwt("dist/probe_align.hwt", layout, [Picture.from_rgba(p.width, p.height, p.convert("RGBA").tobytes()) for p in pics],
          title="Align", author="hwtface", screen="HWHD14", version="1.0.0", cover=jpeg(bg, (506, 853)), icon=jpeg(bg, (206, 347)))
bg.save("dist/probe_align_bg.png"); print("ok")
