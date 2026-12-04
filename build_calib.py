#!/usr/bin/env python3
"""Calibration face: 4 minute hands, each with a different rect/pivot convention."""
import io, os
from PIL import Image, ImageDraw
from hwface import design, neon, proto, preview
from hwface.hwt import Picture, write_hwt

CX, CY = neon.CX, neon.CY
W, H = 286, 482
V_MIN = 153

def solid_hand(length, tail=14, width=5, col=(255, 255, 255, 255)):
    m = 4
    w, h = width + 2 * m, length + tail + 2 * m
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([m, m, m + width - 1, m + length + tail - 1], fill=col)
    return img, (w // 2, m + length)

pics = design.Pictures()
bg = pics.add(neon.dial())
layers = [{"kind": "image", "image": bg, "x": 0, "y": 0}]
hands = []

def add(spec): hands.append(spec)

# V1 (length 50): rect centred on pivot, pivot RELATIVE to the image
img, p = solid_hand(50); i = pics.add(img)
add({"kind": "hand", "image": i, "rect": (CX - p[0], CY - p[1], img.width, img.height), "pivot": p, "from": 0, "to": 360, "source": V_MIN})
# V2 (length 80): full-screen image, rect (0,0), pivot absolute = relative
full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
img, p = solid_hand(80); full.alpha_composite(img, (CX - p[0], CY - p[1])); i = pics.add(full)
add({"kind": "hand", "image": i, "rect": (0, 0, W, H), "pivot": (CX, CY), "from": 0, "to": 360, "source": V_MIN})
# V3 (length 105): rect origin = rotation centre on screen, pivot RELATIVE
img, p = solid_hand(105); i = pics.add(img)
add({"kind": "hand", "image": i, "rect": (CX, CY, img.width, img.height), "pivot": p, "from": 0, "to": 360, "source": V_MIN})
# V4 (length 125): image at (0,0), pivot ABSOLUTE
img, p = solid_hand(125); i = pics.add(img)
add({"kind": "hand", "image": i, "rect": (0, 0, img.width, img.height), "pivot": (CX, CY), "from": 0, "to": 360, "source": V_MIN})

c = pics.add(neon.cap())
hands.append({"kind": "image", "image": c, "x": CX - 12, "y": CY - 12})
layout = proto.layout([proto.group(0, layers=layers), proto.group(1, layers=hands)], title_en="Calib", screen_size="286x482")

def jpeg(img, size):
    o = io.BytesIO(); img.convert("RGB").resize(size, Image.LANCZOS).save(o, "JPEG", quality=88); return o.getvalue()
cover = pics[bg]
os.makedirs("dist", exist_ok=True)
write_hwt("dist/calib.hwt", layout, [Picture.from_rgba(p.width, p.height, p.convert("RGBA").tobytes()) for p in pics],
          title="Calib", author="hwtface", screen="HWHD14", version="1.0.0", cover=jpeg(cover, (506, 853)), icon=jpeg(cover, (206, 347)))
print("ok", os.path.getsize("dist/calib.hwt"))
