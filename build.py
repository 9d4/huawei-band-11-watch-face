#!/usr/bin/env python3
"""Build the Band 11 analog face (.hwt) plus previews.

    python3 build.py                    # dist/analog.hwt + previews
    python3 build.py --no-weather       # drop the weather/temperature widget
    python3 build.py --no-aod           # single-screen face, no always-on layers
"""

import argparse
import io
import os
import sys

from PIL import Image

from hwface import design, preview
from hwface.hwt import Picture, parse_bin, write_hwt

SCREEN = "HWHD14"  # Band 11, 286 x 482


def jpeg(img, size, quality=88):
    out = io.BytesIO()
    img.convert("RGB").resize(size, Image.LANCZOS).save(out, "JPEG", quality=quality)
    return out.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--name", default="analog")
    ap.add_argument("--probe", action="store_true", help="build the minimal digital probe face instead")
    ap.add_argument("--no-weather", action="store_true")
    ap.add_argument("--no-temp", action="store_true")
    ap.add_argument("--no-aod", action="store_true")
    args = ap.parse_args(argv)

    os.makedirs(args.out, exist_ok=True)
    if args.probe:
        layout, pics, layers, layers_aod = design.build_probe()
        args.name = "probe" if args.name == "analog" else args.name
    else:
        layout, pics, layers, layers_aod = design.build(
            aod=not args.no_aod,
            weather=not args.no_weather,
            temp=not args.no_temp,
        )

    face = preview.render(layers, pics)
    face.save(os.path.join(args.out, f"{args.name}-preview.png"))
    # 2x for looking at on a desktop screen
    face.resize((design.W * 2, design.H * 2), Image.NEAREST).save(os.path.join(args.out, f"{args.name}-preview@2x.png"))

    if layers_aod:
        preview.render(layers_aod, pics).save(os.path.join(args.out, f"{args.name}-aod-preview.png"))

    cover = jpeg(face, (506, 853))
    icon = jpeg(face, (206, 347))

    path = os.path.join(args.out, f"{args.name}.hwt")
    binary = write_hwt(
        path,
        layout,
        [Picture.from_rgba(im.width, im.height, im.convert("RGBA").tobytes()) for im in pics],
        title="Analog",
        author="hwtface",
        screen=SCREEN,
        version="1.0.0",
        cover=cover,
        icon=icon,
    )

    # read back: layout survives, pictures round-trip
    layout2, pics2 = parse_bin(binary)
    assert layout2 == layout, "layout changed on the way in"
    assert len(pics2) == len(pics), "picture count changed"

    # picture 1 is the AOD background (picture 0 is the normal one)
    lit = sum(1 for px in pics[1].getdata() if px[3]) if layers_aod else 0
    print(f"{path}: {os.path.getsize(path)} bytes, {len(pics)} pictures, binary {len(binary)} bytes")
    print(f"layout {len(layout)} bytes; AOD picture {lit} lit px = {100 * lit / (design.W * design.H):.1f}% of the panel")
    return 0


if __name__ == "__main__":
    sys.exit(main())
