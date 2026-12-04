#!/usr/bin/env python3
"""Probe face: live value of value-codes START..START+79 next to their labels."""
import io, os, sys
from PIL import Image, ImageDraw, ImageFont
from hwface import design, proto
from hwface.hwt import Picture, write_hwt

START = int(sys.argv[1]) if len(sys.argv) > 1 else 1
W, H = 286, 482
bg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
d = ImageDraw.Draw(bg)
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 15)
for c in range(4):
    for r in range(20):
        code = START + r + 20 * c
        d.text((6 + c * 71, 22 + r * 22), f"{code:>3}", font=lab, fill=(255, 190, 60, 255))
d.text((6, 4), f"codes {START}-{START + 79}", font=lab, fill=(255, 255, 255, 255))

pics = design.Pictures()
b = pics.add(bg)
digits = [pics.add(design.digit_cell(str(i), (10, 16), colour=(255, 255, 255, 255))) for i in range(10)]
blank = pics.add(Image.new("RGBA", (10, 16), (0, 0, 0, 0)))
nums = []
for c in range(4):
    for r in range(20):
        code = START + r + 20 * c
        nums.append({"kind": "number", "images": digits, "defaults": (digits[0], blank),
                     "x": 6 + c * 71 + 34, "y": 22 + r * 22, "align": 0, "source": code})
layout = proto.layout([proto.group(0, layers=[{"kind": "image", "image": b, "x": 0, "y": 0}]),
                       proto.group(2, layers=nums)], title_en="Probe", screen_size="286x482")
def jpeg(img, size):
    o = io.BytesIO(); img.convert("RGB").resize(size, Image.LANCZOS).save(o, "JPEG", quality=88); return o.getvalue()
out = f"dist/probe_{START}.hwt"
os.makedirs("dist", exist_ok=True)
write_hwt(out, layout, [Picture.from_rgba(p.width, p.height, p.convert("RGBA").tobytes()) for p in pics],
          title="Probe", author="hwtface", screen="HWHD14", version="1.0.0", cover=jpeg(bg, (506, 853)), icon=jpeg(bg, (206, 347)))
print(out, os.path.getsize(out))
