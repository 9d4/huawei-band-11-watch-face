#!/usr/bin/env python3
"""Small probe: live values for an explicit list of value codes."""
import io, os, sys
from PIL import Image, ImageDraw, ImageFont
from hwface import design, neon, proto
from hwface.hwt import Picture, write_hwt
codes = [int(c) for c in sys.argv[1].split(",")]
name = sys.argv[2] if len(sys.argv) > 2 else "probe_small"
W, H = 286, 482
bg = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(bg)
lab = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)
pics = design.Pictures()
dc = (16, 30)
digits = [pics.add(neon.cell(str(i), dc)) for i in range(10)]
blank = pics.add(Image.new("RGBA", dc, (0, 0, 0, 0)))
rows = (len(codes) + 1) // 2
layers = []
for i, code in enumerate(codes):
    col, row = divmod(i, rows)
    x0, y0 = 10 + col * 140, 60 + row * 52
    d.text((x0, y0 + 2), f"{code:>3}", font=lab, fill=(255, 190, 60, 255))
    layers.append({"kind": "number", "images": digits, "defaults": (digits[0], blank), "x": x0 + 62, "y": y0, "align": 0, "source": code})
b = pics.add(bg)
layout = proto.layout([proto.group(0, layers=[{"kind": "image", "image": b, "x": 0, "y": 0}]), proto.group(2, layers=layers)], title_en="Probe", screen_size="286x482")
def jpeg(img, size):
    o = io.BytesIO(); img.convert("RGB").resize(size, Image.LANCZOS).save(o, "JPEG", quality=88); return o.getvalue()
os.makedirs("dist", exist_ok=True)
write_hwt(f"dist/{name}.hwt", layout, [Picture.from_rgba(p.width, p.height, p.convert("RGBA").tobytes()) for p in pics],
          title="Probe", author="hwtface", screen="HWHD14", version="1.0.0", cover=jpeg(bg, (506, 853)), icon=jpeg(bg, (206, 347)))
print(name, len(layers), "layers")
