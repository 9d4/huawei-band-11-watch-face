"""Render what the band should show, from the same spec the layout is built from."""

import math

from PIL import Image, ImageDraw, ImageFont

from . import design

SAMPLE = {"hour": 10, "minute": 9, "day": 3, "battery": 82, "temp": 18, "weekday": "THU", "icon": 0, "month": 12}


def _digits(pics, indices, value, places):
    """Lay out a number the way a combinedRes layer does: right-aligned in its box."""
    text = str(abs(int(value))).rjust(places)[-places:]
    out = []
    cell = pics[indices[0]].width
    for i, ch in enumerate(text):
        if ch != " ":
            out.append((pics[indices[int(ch)]], i * cell))
    return out


def render(layers, pics, values=None, background=None):
    values = {**SAMPLE, **(values or {})}
    img = Image.new("RGBA", (design.W, design.H), (0, 0, 0, 255))
    for item in layers:
        kind = item[0]
        if kind == "image":
            _, index, x, y = item
            img.alpha_composite(pics[index], (x, y))
        elif kind == "text":
            _, source, x, y = item
            d = ImageDraw.Draw(img)
            f = design.font(20)
            text = values["weekday"] if source == 231 else "?"
            box = d.textbbox((0, 0), text, font=f)
            d.text((x - (box[2] - box[0]) / 2 - box[0], y - (box[3] - box[1]) / 2 - box[1]), text, font=f, fill=design.draw.DATE)
        elif kind == "number":
            if item[5] == "day":
                _, indices, x, y, places, _ = item
                for pic, dx in _digits(pics, indices, values["day"], 2):
                    img.alpha_composite(pic, (x + dx, y))
            elif item[5] == "month":
                _, indices, x, y, places, _ = item
                for pic, dx in _digits(pics, indices, values["month"], 2):
                    img.alpha_composite(pic, (x + dx, y))
            elif item[5] == "battery":
                _, indices, x, y, places, _ = item
                for pic, dx in _digits(pics, indices, values["battery"], 3):
                    img.alpha_composite(pic, (x + dx, y))
            elif item[5] == "temp":
                _, indices, x, y, places, _ = item
                for pic, dx in _digits(pics, indices, values["temp"], 2):
                    img.alpha_composite(pic, (x + dx, y))
        elif kind == "digit":
            # a digit layer picks one picture by value: here, the sample value
            _, indices, x, y, sample = item
            img.alpha_composite(pics[indices[sample]], (x, y))
        elif kind == "hand":
            _, index, x, y, which = item
            angle = values["minute"] * 6 if which == "minute" else (values["hour"] % 12) * 30 + values["minute"] * 0.5
            # rotate on a full-size canvas: a hand is far longer than it is wide
            canvas = Image.new("RGBA", (design.W, design.H), (0, 0, 0, 0))
            canvas.alpha_composite(pics[index], (x, y))
            img.alpha_composite(canvas.rotate(-angle, resample=Image.BICUBIC, center=(design.CX, design.CY)))
    return img


def with_device(img, scale=1):
    """A plain render of the panel; no bezel, this is a spec sheet, not a photo."""
    return img
