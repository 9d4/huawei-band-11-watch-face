"""Art for the Band 11 analog face, drawn with Pillow.

Everything is drawn at SS x resolution and downsampled, because Pillow has no
anti-aliasing for polygons and lines.
"""

import math

from PIL import Image, ImageDraw

SS = 4

# palette
BG = (11, 12, 14, 255)
RING = (30, 33, 38, 255)
TICK = (58, 63, 71, 255)
TICK_MAJOR = (92, 99, 110, 255)
HAND = (242, 240, 236, 255)
ACCENT = (224, 164, 88, 255)
DATE = (154, 161, 171, 255)
BATTERY = (108, 115, 125, 255)

W, H = 286, 482
CX, CY = 143, 236
RADIUS = 122


def _canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def _down(img, w, h):
    return img.resize((w, h), Image.LANCZOS)


def _polar(cx, cy, r, deg):
    """Degrees clockwise from twelve o'clock."""
    a = math.radians(deg)
    return cx + r * math.sin(a), cy - r * math.cos(a)


def background(aod=False):
    img = _canvas(W, H)
    d = ImageDraw.Draw(img)
    if not aod:
        d.rectangle([0, 0, W * SS, H * SS], fill=BG)
    cx, cy, r = CX * SS, CY * SS, RADIUS * SS
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RING, width=SS)
    for i in range(60):
        deg = i * 6
        major = i % 5 == 0
        twelve = i == 0
        length = (14 if twelve else 10 if major else 5) * SS
        width = (3 if twelve else 3 if major else 2) * SS
        colour = ACCENT if twelve else TICK_MAJOR if major else TICK
        x1, y1 = _polar(cx, cy, r - length, deg)
        x2, y2 = _polar(cx, cy, r - SS, deg)
        d.line([x1, y1, x2, y2], fill=colour, width=width)
    if aod:
        # AOD: the ring and the hour marks only, so the lit area stays far under 20 %
        img = _down(img, W, H)
        return img
    return _down(img, W, H)


def hand(length, tail, base_w, tip_w, colour=HAND):
    """A baton hand pointing at twelve o'clock; returns (image, pivot)."""
    w = int(base_w + 6)
    h = int(length + tail + 6)
    img = _canvas(w, h)
    d = ImageDraw.Draw(img)
    cx = (w / 2) * SS
    pivot = (length + 3) * SS  # y of the pivot inside the canvas
    tip = 3 * SS

    # shaft, tapering towards the tip
    poly = [
        (cx - base_w / 2 * SS, pivot),
        (cx - tip_w / 2 * SS, tip + tip_w / 2 * SS),
        (cx + tip_w / 2 * SS, tip + tip_w / 2 * SS),
        (cx + base_w / 2 * SS, pivot),
    ]
    d.polygon(poly, fill=colour)
    # rounded tip and pivot end
    d.ellipse(
        [
            cx - tip_w / 2 * SS,
            tip,
            cx + tip_w / 2 * SS,
            tip + tip_w * SS,
        ],
        fill=colour,
    )
    d.ellipse(
        [
            cx - base_w / 2 * SS,
            pivot - base_w / 2 * SS,
            cx + base_w / 2 * SS,
            pivot + base_w / 2 * SS,
        ],
        fill=colour,
    )
    # counterweight tail
    tail_w = max(3, base_w - 4)
    d.rounded_rectangle(
        [cx - tail_w / 2 * SS, pivot, cx + tail_w / 2 * SS, pivot + tail * SS],
        radius=tail_w / 2 * SS,
        fill=colour,
    )
    return _down(img, w, h), (int(round(w / 2)), int(round(length + 3)))


def cap():
    img = _canvas(20, 20)
    d = ImageDraw.Draw(img)
    c = 10 * SS
    d.ellipse([c - 9 * SS, c - 9 * SS, c + 9 * SS, c + 9 * SS], fill=BG)
    d.ellipse([c - 7 * SS, c - 7 * SS, c + 7 * SS, c + 7 * SS], outline=ACCENT, width=2 * SS)
    d.ellipse([c - 2 * SS, c - 2 * SS, c + 2 * SS, c + 2 * SS], fill=ACCENT)
    return _down(img, 20, 20)


def _sun(d, cx, cy, r, colour):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    for i in range(8):
        x1, y1 = _polar(cx, cy, r * 1.45, i * 45)
        x2, y2 = _polar(cx, cy, r * 2.0, i * 45)
        d.line([x1, y1, x2, y2], fill=colour, width=int(r * 0.45))


def _cloud(d, cx, cy, s, colour):
    d.ellipse([cx - s, cy - s * 0.75, cx + s * 0.1, cy + s * 0.35], fill=colour)
    d.ellipse([cx - s * 0.35, cy - s * 1.05, cx + s * 0.75, cy + s * 0.3], fill=colour)
    d.ellipse([cx + s * 0.15, cy - s * 0.6, cx + s * 1.05, cy + s * 0.35], fill=colour)
    d.rounded_rectangle([cx - s, cy - s * 0.1, cx + s * 1.05, cy + s * 0.4], radius=s * 0.25, fill=colour)


def _drops(d, cx, cy, s, colour, n=3, snow=False):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * s * 0.75
        y = cy + (s * 0.15 if i % 2 else s * 0.05)
        if snow:
            for a in (0, 60, 120):
                x1, y1 = _polar(x, y, s * 0.42, a)
                x2, y2 = _polar(x, y, s * 0.42, a + 180)
                d.line([x1, y1, x2, y2], fill=colour, width=int(s * 0.16))
        else:
            d.line([x, y, x - s * 0.14, y + s * 0.5], fill=colour, width=int(s * 0.2))


def _bolt(d, cx, cy, s, colour):
    d.polygon(
        [
            (cx + s * 0.25, cy),
            (cx - s * 0.15, cy + s * 0.55),
            (cx + s * 0.1, cy + s * 0.55),
            (cx - s * 0.2, cy + s * 1.1),
            (cx + s * 0.45, cy + s * 0.35),
            (cx + s * 0.15, cy + s * 0.35),
        ],
        fill=colour,
    )


def weather_icon(kind, size=32, colour=DATE):
    """kind: one of the shapes below."""
    img = _canvas(size, size)
    d = ImageDraw.Draw(img)
    s = size * SS
    c = s / 2
    if kind == "sun":
        _sun(d, c, c, s * 0.17, colour)
    elif kind == "cloud":
        _cloud(d, c, c * 0.95, s * 0.19, colour)
    elif kind == "overcast":
        _cloud(d, c - s * 0.06, c * 0.8, s * 0.15, colour)
        _cloud(d, c + s * 0.08, c * 1.05, s * 0.19, colour)
    elif kind == "suncloud":
        _sun(d, c - s * 0.15, c * 0.72, s * 0.12, colour)
        _cloud(d, c + s * 0.06, c * 1.02, s * 0.18, colour)
    elif kind in ("rain", "showers"):
        _cloud(d, c, c * 0.82, s * 0.18, colour)
        _drops(d, c, c * 1.12, s * 0.16, colour, 3)
    elif kind == "thunder":
        _cloud(d, c, c * 0.78, s * 0.18, colour)
        _bolt(d, c, c * 0.95, s * 0.22, colour)
    elif kind == "sleet":
        _cloud(d, c, c * 0.78, s * 0.18, colour)
        _drops(d, c - s * 0.12, c * 1.1, s * 0.16, colour, 2)
        _drops(d, c + s * 0.16, c * 1.1, s * 0.14, colour, 1, snow=True)
    elif kind == "snow":
        _cloud(d, c, c * 0.78, s * 0.18, colour)
        _drops(d, c, c * 1.12, s * 0.16, colour, 3, snow=True)
    elif kind == "fog":
        _cloud(d, c, c * 0.7, s * 0.17, colour)
        for i in range(3):
            y = c * 1.05 + i * s * 0.12
            d.line([c - s * 0.24 + i * s * 0.03, y, c + s * 0.24 - i * s * 0.03, y], fill=colour, width=int(s * 0.07))
    elif kind == "dust":
        _cloud(d, c, c * 0.75, s * 0.17, colour)
        for i in range(4):
            x = c - s * 0.2 + i * s * 0.13
            d.ellipse([x, c * 1.1, x + s * 0.07, c * 1.1 + s * 0.07], fill=colour)
    elif kind == "wind":
        for i in range(3):
            y = c * 0.75 + i * s * 0.16
            d.arc([c - s * 0.3, y - s * 0.1, c + s * 0.05, y + s * 0.1], 250, 110, fill=colour, width=int(s * 0.07))
            d.line([c - s * 0.05, y, c + s * 0.3, y], fill=colour, width=int(s * 0.07))
    elif kind == "haze":
        _sun(d, c, c * 0.78, s * 0.14, colour)
        for i in range(2):
            y = c * 1.05 + i * s * 0.13
            d.line([c - s * 0.22, y, c + s * 0.22, y], fill=colour, width=int(s * 0.07))
    else:  # unknown
        _cloud(d, c, c, s * 0.18, colour)
    return _down(img, size, size)


# icon byte the phone sends (Gadgetbridge Weather.iconToByte) -> shape
WEATHER_SHAPES = {
    0x00: "sun", 0x01: "suncloud", 0x02: "overcast", 0x03: "showers",
    0x04: "thunder", 0x05: "thunder", 0x06: "sleet",
    0x07: "rain", 0x08: "rain", 0x09: "rain", 0x0A: "rain", 0x0B: "rain",
    0x0C: "rain", 0x0D: "snow", 0x0E: "snow", 0x0F: "snow", 0x10: "snow",
    0x11: "snow", 0x12: "fog", 0x13: "sleet", 0x14: "dust",
    0x15: "rain", 0x16: "rain", 0x17: "rain", 0x18: "rain", 0x19: "rain",
    0x1A: "snow", 0x1B: "snow", 0x1C: "snow", 0x1D: "dust", 0x1E: "dust",
    0x1F: "dust", 0x20: "snow", 0x21: "sun", 0x22: "snow", 0x23: "wind",
    0x35: "haze",
}
ICON_SLOTS = 0x36  # picture list is indexed by the icon byte


def weather_icons(size=32):
    return [weather_icon(WEATHER_SHAPES.get(i, "unknown"), size) for i in range(ICON_SLOTS)]
