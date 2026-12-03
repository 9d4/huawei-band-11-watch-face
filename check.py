#!/usr/bin/env python3
"""Structural checks on a built face, plus a text render of its preview.

    python3 check.py dist/analog.hwt
    python3 check.py dist/analog-preview.png
"""

import sys
import zipfile

from PIL import Image

from hwface import parse
from hwface.hwt import parse_bin

RAMP = " .:-=+*#%@"


def ascii_art(img, width=88):
    height = max(1, round(img.height * (width / img.width) * 0.5))
    small = img.convert("L").resize((width, height), Image.BOX)
    px = list(small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata())
    lo, hi = min(px), max(px)
    span = max(1, hi - lo)
    rows = [
        "".join(RAMP[min(len(RAMP) - 1, (px[y * width + x] - lo) * (len(RAMP) - 1) // span)] for x in range(width))
        for y in range(height)
    ]
    return "\n".join(rows)


def check(path):
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    for required in ("description.xml", "com.huawei.watchface", "preview/cover.jpg", "preview/icon_small.jpg"):
        assert required in names, "missing " + required

    xml = z.read("description.xml").decode()
    screen = xml.split("<screen>")[1].split("</screen>")[0]
    assert screen == "HWHD14", "wrong screen code: " + screen
    assert "<HwTheme>" in xml, "root element must be HwTheme"

    layout, pics = parse_bin(z.read("com.huawei.watchface"))
    print(f"{path}: {len(pics)} pictures, layout {len(layout)} bytes, screen {screen}")
    print("titles:", parse.titles(layout))

    els = parse.elements(layout)
    used = set()
    for el in els:
        for i in el.get("images") or ():
            assert 0 <= i < len(pics), f"picture {i + 1} referenced but missing"
            used.add(i)
        for i in el.get("defaults") or ():
            assert 0 <= i < len(pics), f"default picture {i + 1} referenced but missing"
            used.add(i)

    print(f"{len(els)} layers, {len(used)}/{len(pics)} pictures used")
    for el in els:
        where = el.get("rect") or (el.get("x"), el.get("y"))
        extra = ""
        if el["kind"] in ("digit", "number"):
            extra = f" source={el['source']} images={len(el['images'])}"
        elif el["kind"] == "text":
            extra = f" source={el['source']} font={el['font']} align={el['align']}"
        elif el["kind"] == "hand":
            extra = f" source={el['source']} pivot={el['pivot']} {el['from_angle']}->{el['to_angle']}"
        amb = {None: "-", 0: "normal", 1: "aod", 2: "both"}[el.get("ambient")]
        print(f"  g{el['group']} {el['kind']:<6} {str(where):<26} ambient={amb}{extra}")

    for i, p in enumerate(pics):
        lit = sum(1 for j in range(0, len(p.raw), 4) if p.raw[j + 3])
        if 0 < lit < p.w * p.h:
            print(f"picture {i + 1:>3} {p.w}x{p.h}: {100 * lit / (p.w * p.h):5.1f}% of its box lit")
    print(f"binary {len(z.read('com.huawei.watchface')) / 1024:.0f} KiB, file {len(open(path, 'rb').read()) / 1024:.0f} KiB")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg.endswith(".hwt"):
            check(arg)
        else:
            print(ascii_art(Image.open(arg)))
