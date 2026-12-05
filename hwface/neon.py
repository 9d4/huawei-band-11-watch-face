"""Neon Roman analog face for the Band 11 (HWHD14, 286 x 482)."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from . import proto, design as base

W, H = 286, 482
CX, CY = 143, 215
R = 132
SS = 3
NEON = (70, 215, 255, 255)
NEON_D = (30, 110, 140, 255)
WHITE = (225, 250, 255, 255)
import os
ZEN = os.path.join(os.path.dirname(__file__), "fonts", "ZenMaruGothic-Bold.ttf")
SERIF = ZEN
NAME = "ヂィマンダ"          # shown above the dial, same font as the date row
NAME_Y = 28                 # top of the name picture; dial ring starts at CY - R = 83

# value codes confirmed in design.py
V_DAY = 17
V_DAY_RAW = 29
V_HOUR_HAND = 150
V_MINUTE_HAND = 153


def _glow(layer, r):
    b = layer.filter(ImageFilter.GaussianBlur(r * SS / 2))
    out = Image.alpha_composite(Image.new("RGBA", layer.size, (0, 0, 0, 0)), b)
    out = Image.alpha_composite(out, b)
    return Image.alpha_composite(out, layer)


def _P(x, y):
    return (x * SS, y * SS)


def _pol(r, a):
    t = math.radians(a)
    return CX + r * math.sin(t), CY - r * math.cos(t)


def dial(aod=False):
    col = NEON_D if aod else NEON
    L = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.ellipse([_P(CX - R, CY - R), _P(CX + R, CY + R)], outline=col, width=(2 if aod else 7) * SS)
    if not aod:
        d.ellipse([_P(CX - R + 11, CY - R + 11), _P(CX + R - 11, CY + R - 11)], outline=(*col[:3], 150), width=SS)
        d.ellipse([_P(CX - 82, CY - 82), _P(CX + 82, CY + 82)], outline=(*NEON_D[:3], 200), width=SS)
        for i in range(60):
            if i % 5:
                d.line([_P(*_pol(R - 14, i * 6)), _P(*_pol(R - 19, i * 6))], fill=(*col[:3], 210), width=2 * SS)
    f = ImageFont.truetype(ZEN, (16 if aod else 20) * SS)
    rom = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for i, t in enumerate(rom):
        d.text(_P(*_pol(R - 34, i * 30)), t, font=f, fill=col, anchor="mm")
    out = L if aod else _glow(L, 5)
    bg = Image.new("RGBA", L.size, (0, 0, 0, 255) if aod else (2, 6, 10, 255))
    return Image.alpha_composite(bg, out).resize((W, H), Image.LANCZOS)


def hand(length, tail, width, colour=NEON, second=False, outline=False):
    m = 12
    w, h = int(width + 2 * m), int(length + tail + 2 * m)
    w += w % 2
    h += h % 2
    L = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    cx, piv = w / 2, m + length
    if second:
        d.line([_P(cx, piv + tail), _P(cx, m)], fill=colour, width=int(1.6 * SS))
        d.ellipse([_P(cx - 6, piv - 6), _P(cx + 6, piv + 6)], fill=colour)
    elif outline:
        d.rounded_rectangle([_P(cx - width / 2, m), _P(cx + width / 2, piv + tail)], radius=3 * SS, outline=colour, width=2 * SS)
    else:
        d.rounded_rectangle([_P(cx - width / 2, m), _P(cx + width / 2, piv + tail)], radius=3 * SS, fill=colour)
    img = L if outline else _glow(L, 4)
    return img.resize((w, h), Image.LANCZOS), (int(round(cx)), int(round(piv)))


def cap(aod=False):
    L = Image.new("RGBA", (24 * SS, 24 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    c = 12 * SS
    d.ellipse([c - 9 * SS, c - 9 * SS, c + 9 * SS, c + 9 * SS], fill=(2, 6, 10, 255), outline=NEON_D if aod else NEON, width=3 * SS)
    return (L if aod else _glow(L, 3)).resize((24, 24), Image.LANCZOS)


def cell(ch, size, colour=NEON):
    w, h = size
    img = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(ZEN, int(h * 0.80) * 4)
    box = d.textbbox((0, 0), ch, font=f)
    d.text(((w * 4 - (box[2] - box[0])) / 2 - box[0], (h * 4 - (box[3] - box[1])) / 2 - box[1]), ch, font=f, fill=colour)
    return _glow(img, 2).resize((w, h), Image.LANCZOS) if False else img.resize((w, h), Image.LANCZOS)


def label(text, size=26, colour=NEON, aod=False):
    """One line of text, centred in its own picture, drawn 4x with the same glow as the dial."""
    f = ImageFont.truetype(ZEN, size * 4)
    box = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textbbox((0, 0), text, font=f)
    w, h = box[2] - box[0], box[3] - box[1]
    pad = 12 * 4
    L = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((pad - box[0], pad - box[1]), text, font=f, fill=colour)
    img = L if aod else _glow(L, 4)
    return img.resize((img.width // 4, img.height // 4), Image.LANCZOS)


def build(*, aod=True, month_code=None, month_font=146, weekday_code=None, name=NAME, name_y=28):
    pics = base.Pictures()
    layers, layers_aod = [], []

    def seen(e, on_aod=False):
        layers.append(e)
        if on_aod:
            layers_aod.append(e)

    bg = pics.add(dial())
    bg_aod = pics.add(dial(True)) if aod else None
    both = 2 if aod else None

    bg_layers = [{"kind": "image", "image": bg, "x": 0, "y": 0, "ambient": 0 if aod else None}]
    seen(("image", bg, 0, 0))
    if aod:
        bg_layers.append({"kind": "image", "image": bg_aod, "x": 0, "y": 0, "ambient": 1})
        layers_aod.append(("image", bg_aod, 0, 0))

    # name above the dial: normal = glow, AOD = dim, same Zen Maru Bold as the date row
    if name:
        img = label(name)
        i = pics.add(img)
        nx, ny = (W - img.width) // 2, name_y
        bg_layers.append({"kind": "image", "image": i, "x": nx, "y": ny, "ambient": 0 if aod else None})
        seen(("image", i, nx, ny))
        if aod:
            img2 = label(name, colour=NEON_D, aod=True)
            j = pics.add(img2)
            bg_layers.append({"kind": "image", "image": j, "x": (W - img2.width) // 2, "y": name_y, "ambient": 1})
            layers_aod.append(("image", j, (W - img2.width) // 2, name_y))

    # hands: normal = filled glow, AOD = dim outline (separate layers, ambient 0 / 1)
    time_layers = []
    for length, tail, width, source, which in ((70, 16, 7, V_HOUR_HAND, "hour"), (110, 18, 6, V_MINUTE_HAND, "minute")):
        img, piv = hand(length, tail, width)
        i = pics.add(img)
        rect = (CX - img.width // 2, CY - img.height // 2, img.width, img.height)
        time_layers.append({"kind": "hand", "image": i, "rect": rect, "pivot": piv, "from": 0, "to": 360, "source": source, "ambient": 0 if aod else None})
        seen(("hand", i, CX - piv[0], CY - piv[1], which))
        if aod:
            img2, piv2 = hand(length, tail, width, NEON_D, outline=True)
            j = pics.add(img2)
            rect2 = (CX - img2.width // 2, CY - img2.height // 2, img2.width, img2.height)
            time_layers.append({"kind": "hand", "image": j, "rect": rect2, "pivot": piv2, "from": 0, "to": 360, "source": source, "ambient": 1})
            layers_aod.append(("hand", j, CX - piv2[0], CY - piv2[1], which))
    c = pics.add(cap())
    time_layers.append({"kind": "image", "image": c, "x": CX - 12, "y": CY - 12, "ambient": 0 if aod else None})
    seen(("image", c, CX - 12, CY - 12))
    if aod:
        c2 = pics.add(cap(True))
        time_layers.append({"kind": "image", "image": c2, "x": CX - 12, "y": CY - 12, "ambient": 1})
        layers_aod.append(("image", c2, CX - 12, CY - 12))

    # date row, Japanese style: [month]月[day]日 (曜), Zen Maru Gothic Bold
    dc = (12, 30)
    kc = (23, 30)
    wc = (46, 30)
    digits = [pics.add(cell(str(i), dc)) for i in range(10)]
    blank = pics.add(Image.new("RGBA", dc, (0, 0, 0, 0)))
    tsuki = pics.add(cell("月", kc))
    hi = pics.add(cell("日", kc))
    # weekday pictures indexed by value; slot 0 and 7 are both Sunday so either
    # numbering (Sun=0 or Sun=7) works. Thursday = 4 was confirmed by the probe.
    names = ["日", "月", "火", "水", "木", "金", "土", "日"]
    wk = [pics.add(cell("(" + n + ")", wc)) for n in names] if weekday_code is not None else []
    row_y = 388
    box = 2 * dc[0]
    total = (box + kc[0]) * (2 if month_code is not None else 1) + ((wc[0] + 2) if wk else 0)
    x = (W - total) // 2
    info = []
    if month_code is not None:
        info.append({"kind": "number", "images": digits, "defaults": (digits[0], blank), "x": x + box, "y": row_y, "align": 2, "source": month_code})
        seen(("number", digits, x, row_y, 2, "month"))
        info.append({"kind": "image", "image": tsuki, "x": x + box, "y": row_y})
        seen(("image", tsuki, x + box, row_y))
        x += box + kc[0]
    # day: one picture per value 0..31 ("00".."31"), picked by the raw date code (29), so it is always zero-padded
    dayimgs = [pics.add(cell(f"{i:02d}", (box, dc[1]))) for i in range(32)]
    info.append({"kind": "digit", "images": dayimgs, "x": x, "y": row_y, "source": V_DAY_RAW})
    seen(("digit", dayimgs, x, row_y, 3))
    info.append({"kind": "image", "image": hi, "x": x + box, "y": row_y})
    seen(("image", hi, x + box, row_y))
    if wk:
        wx = x + box + kc[0] + 2
        info.append({"kind": "digit", "images": wk, "x": wx, "y": row_y, "source": weekday_code})
        seen(("digit", wk, wx, row_y, 4))

    groups = [proto.group(0, layers=bg_layers), proto.group(1, layers=time_layers), proto.group(2, layers=info)]
    layout = proto.layout(groups, title_en="Neon Roman", screen_size="286x482")
    return layout, pics, layers, layers_aod
