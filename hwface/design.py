"""Face design for the Huawei Band 11 (HWHD14, 286 x 482)."""

import os

from PIL import Image, ImageDraw, ImageFont

from . import draw, proto

W, H = 286, 482
CX, CY = 143, 236
RADIUS = 122

FONT_PATHS = [
    "/usr/share/fonts/liberation/LiberationSans-%s.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf",
]

# value codes (TemplateWatch2 valueType, from Huawei's band spec)
V_WEEKDAY = 231
V_DAY = 17
V_BATTERY = 9
V_HOUR_HAND = 150
V_MINUTE_HAND = 153
V_WEATHER_ICON = 53
SAMPLE_ICON = 0x00  # sunny, for the preview
V_TEMPERATURE = 4

# device fonts: Roboto 20 on the bands is code 146
FONT_SMALL = 146


def font(size, bold=False):
    for pattern in FONT_PATHS:
        path = pattern % ("Bold" if bold else "Regular") if "%s" in pattern else pattern
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    raise RuntimeError("no usable font found")


class Pictures(list):
    def add(self, img):
        """Append a PIL image and return its picture index (0 = picture "001")."""
        self.append(img)
        return len(self) - 1


def digit_cell(char, size=(18, 28), colour=draw.DATE):
    """One character in a fixed cell, drawn 4x and downsampled."""
    w, h = size
    img = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(int(h * 0.78) * 4)
    box = d.textbbox((0, 0), char, font=f)
    d.text(
        ((w * 4 - (box[2] - box[0])) / 2 - box[0], (h * 4 - (box[3] - box[1])) / 2 - box[1]),
        char,
        font=f,
        fill=colour,
    )
    return img.resize((w, h), Image.LANCZOS)


def build(*, aod=True, weather=True, temp=True, hands=True):
    """Return (layout bytes, pictures, preview layers, AOD preview layers)."""
    pics = Pictures()
    layers, layers_aod = [], []

    def seen(entry, on_aod=False):
        layers.append(entry)
        if on_aod:
            layers_aod.append(entry)

    # ---------- pictures ----------
    bg = pics.add(draw.background())
    bg_aod = pics.add(draw.background(aod=True)) if aod else None

    big_cell, small_cell = (24, 36), (16, 24)
    big_digits = [pics.add(digit_cell(str(i), big_cell, colour=draw.HAND)) for i in range(10)]
    small_digits = [pics.add(digit_cell(str(i), small_cell)) for i in range(10)]
    big_blank = pics.add(Image.new("RGBA", big_cell, (0, 0, 0, 0)))
    small_blank = pics.add(Image.new("RGBA", small_cell, (0, 0, 0, 0)))
    percent = pics.add(digit_cell("%", small_cell, colour=draw.BATTERY))
    minus = pics.add(digit_cell("-", small_cell))

    icons = [pics.add(i) for i in draw.weather_icons(28)] if weather else []

    both = 2 if aod else None

    # ---------- group 0: background ----------
    bg_layers = [{"kind": "image", "image": bg, "x": 0, "y": 0, "ambient": 0 if aod else None}]
    if aod:
        bg_layers.append({"kind": "image", "image": bg_aod, "x": 0, "y": 0, "ambient": 1})
    seen(("image", bg, 0, 0))
    if aod:
        seen(("image", bg_aod, 0, 0), on_aod=True)

    # ---------- group 1: time ----------
    time_layers = []
    if hands:
        for length, tail, base_w, tip_w, source in (
            (68, 14, 8, 5, V_HOUR_HAND),
            (104, 18, 6, 4, V_MINUTE_HAND),
        ):
            img, pivot = draw.hand(length, tail, base_w, tip_w)
            index = pics.add(img)
            w, h = img.size
            time_layers.append(
                {
                    "kind": "hand",
                    "image": index,
                    "rect": (CX - pivot[0], CY - pivot[1], w, h),
                    "pivot": (CX, CY),
                    "from": 0,
                    "to": 360,
                    "source": source,
                    "ambient": both,
                }
            )
            seen(("hand", index, CX - pivot[0], CY - pivot[1], "minute" if source == V_MINUTE_HAND else "hour"), on_aod=True)
    cap = pics.add(draw.cap())
    time_layers.append({"kind": "image", "image": cap, "x": CX - 10, "y": CY - 10, "ambient": both})
    seen(("image", cap, CX - 10, CY - 10), on_aod=True)

    # ---------- group 2: date, battery, weather ----------
    day_w = 2 * big_cell[0]
    bat_w = 3 * small_cell[0]
    row_y = 392
    day_x = 80
    bat_x = 140
    info_layers = [
        # weekday name, centred under the dial (device font Roboto 20)
        {
            "kind": "text",
            "rect": (63, 360, 160, 26),
            "color": draw.DATE,
            "font": FONT_SMALL,
            "align": 1,
            "source": V_WEEKDAY,
        },
        # day of month, the biggest number on the screen after the clock
        {
            "kind": "number",
            "images": big_digits,
            "defaults": (big_digits[0], big_blank),
            "x": day_x,
            "y": row_y,
            "align": 0,
            "source": V_DAY,
        },
        # battery percentage, with a % picture so it cannot be read as the date
        {
            "kind": "number",
            "images": small_digits,
            "defaults": (small_digits[0], small_blank),
            "x": bat_x,
            "y": row_y + 8,
            "align": 0,
            "source": V_BATTERY,
        },
        {
            "kind": "image",
            "image": percent,
            "x": bat_x + bat_w,
            "y": row_y + 8,
        },
    ]
    seen(("text", V_WEEKDAY, 143, 373))
    seen(("number", big_digits, day_x, row_y, 2, "day"))
    seen(("number", small_digits, bat_x, row_y + 8, 3, "battery"))
    seen(("image", percent, bat_x + bat_w, row_y + 8))

    if weather:
        info_layers.append({"kind": "digit", "images": icons, "x": 109, "y": 44, "source": V_WEATHER_ICON})
        seen(("digit", icons, 109, 44, SAMPLE_ICON))
    if temp:
        info_layers.append(
            {
                "kind": "number",
                "images": small_digits,
                "defaults": (small_digits[0], small_blank),
                "sign": minus,
                "x": 143,
                "y": 48,
                "align": 0,
                "source": V_TEMPERATURE,
            }
        )
        seen(("number", small_digits, 143, 48, 2, "temp"))

    groups = [
        proto.group(0, layers=bg_layers),
        proto.group(1, layers=time_layers),
        proto.group(2, layers=info_layers),
    ]
    layout = proto.layout(groups, title_en="Analog", screen_size="286x482")
    return layout, pics, layers, layers_aod


def build_probe(*, big=(46, 62)):
    """Minimal digital face: only constructs already confirmed on real bands.

    Its job is to prove that HWHD14 accepts our container at all before the
    analog face (clock hands are the one part not yet seen on hardware).
    """
    pics = Pictures()
    layers = []

    bg = pics.add(draw.background())
    bw, bh = big
    big_digits = [pics.add(digit_cell(str(i), big, colour=draw.HAND)) for i in range(10)]
    small_digits = [pics.add(digit_cell(str(i))) for i in range(10)]
    blank = pics.add(Image.new("RGBA", (18, 28), (0, 0, 0, 0)))

    layers.append(("image", bg, 0, 0))

    cells = 4
    x0 = (W - cells * bw) // 2
    y0 = 170
    for i, source in enumerate((59, 60, 61, 62)):
        x = x0 + i * bw + (6 if i >= 2 else 0)
        layers.append(("digit", big_digits, x, y0, (1, 0, 0, 9)[i]))
    # keep the layout honest: the preview draws 00:00 cells at these x positions
    time_layers = [
        {"kind": "digit", "images": big_digits, "x": x0 + i * bw + (6 if i >= 2 else 0), "y": y0, "source": source}
        for i, source in enumerate((59, 60, 61, 62))
    ]
    date_layers = [
        {"kind": "number", "images": small_digits, "defaults": (small_digits[0], blank), "x": 125, "y": 300, "align": 0, "source": V_DAY},
    ]
    layers.append(("number", small_digits, 125, 300, 2, "day"))

    layout = proto.layout(
        [
            proto.group(0, layers=[{"kind": "image", "image": bg, "x": 0, "y": 0}]),
            proto.group(1, layers=time_layers),
            proto.group(2, layers=date_layers),
        ],
        title_en="Probe",
        screen_size="286x482",
    )
    return layout, pics, layers, []
