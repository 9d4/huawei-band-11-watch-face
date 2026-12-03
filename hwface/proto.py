"""Protobuf (wire format) writer for Huawei watchface layouts.

Field numbers are the ones recovered from Theme Studio exports and working
faces: TemplateWatch2 (watch2.proto). See docs/FORMAT.md.
"""


def varint(value):
    out = bytearray()
    while True:
        b = value & 0x7F
        value >>= 7
        if value:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def int_field(field, value):
    return varint(field << 3) + varint(value)


def blob_field(field, data):
    return varint(field << 3 | 2) + varint(len(data)) + data


def msg(*parts):
    return b"".join(parts)


def point(x, y):
    return msg(int_field(1, x), int_field(2, y))


def rect(x, y, w, h):
    return msg(int_field(1, x), int_field(2, y), int_field(3, w), int_field(4, h))


# layer content field number -> draw type (TemplateWatch2.Layer)
BODY = {"text": 3, "image": 4, "digit": 5, "number": 6, "hand": 8, "bar": 9, "arc": 10}
DRAW = {"text": 0, "image": 1, "digit": 2, "number": 3, "hand": 5, "bar": 6, "arc": 7}


def image_name(index):
    """Picture 0 is called "001" in a layout."""
    return ("%03d" % (index + 1)).encode()


def _ambient(spec, field):
    # absent means "normal screen only"; 1 = AOD only, 2 = both
    a = spec.get("ambient")
    return int_field(field, a) if a is not None else b""


def _body(spec):
    k = spec["kind"]
    if k == "text":
        r, c = spec["rect"], spec["color"]
        return msg(
            blob_field(1, rect(*r)),
            blob_field(2, msg(*(int_field(i + 1, v) for i, v in enumerate(c)))),
            int_field(3, spec["font"]),
            int_field(4, spec.get("align", 1)),
            int_field(5, spec["source"]),
            _ambient(spec, 7),
        )
    if k == "image":
        return msg(
            blob_field(1, image_name(spec["image"])),
            blob_field(2, point(spec["x"], spec["y"])),
            _ambient(spec, 5),
        )
    if k == "digit":
        return msg(
            *(blob_field(1, image_name(i)) for i in spec["images"]),
            blob_field(2, point(spec["x"], spec["y"])),
            int_field(3, spec["source"]),
            _ambient(spec, 6),
        )
    if k == "number":
        return msg(
            *(blob_field(1, image_name(i)) for i in spec["images"]),
            *(blob_field(2, image_name(i)) for i in spec.get("defaults", ())),
            blob_field(3, point(spec["x"], spec["y"])),
            int_field(4, spec.get("align", 1)),
            int_field(5, spec["source"]),
            # resSign: picture used in front of a negative value (temperature)
            blob_field(6, image_name(spec["sign"]) if spec.get("sign") is not None else b""),
            _ambient(spec, 13),
        )
    if k == "hand":
        return msg(
            blob_field(1, image_name(spec["image"])),
            blob_field(2, rect(*spec["rect"])),
            blob_field(3, point(*spec["pivot"])),
            int_field(4, spec["from"]),
            int_field(5, spec["to"]),
            int_field(6, spec["source"]),
            _ambient(spec, 9),
        )
    raise ValueError("draw type not implemented: " + k)


def layer(index, spec):
    return msg(
        int_field(1, index),
        int_field(2, DRAW[spec["kind"]]),
        blob_field(BODY[spec["kind"]], _body(spec)),
    )


def group(label, layers=(), containers=()):
    """label: 0 background, 1 time, 2 date, 3 widgets."""
    parts = [int_field(1, label), int_field(2, 0)]
    parts += [blob_field(5, layer(i, s)) for i, s in enumerate(layers)]
    parts += [blob_field(8, c) for c in containers]
    return msg(*parts)


def container(index, rect_, layers, tap_app=None):
    parts = [int_field(1, index), int_field(2, 0), blob_field(5, rect(*rect_))]
    parts += [blob_field(6, layer(i, s)) for i, s in enumerate(layers)]
    if tap_app is not None:
        parts.append(int_field(8, tap_app))
    return msg(*parts)


def layout(groups, title_en="", title_cn="", screen_size=""):
    return msg(
        *(blob_field(1, g) for g in groups),
        blob_field(2, title_en.encode()),
        blob_field(3, title_cn.encode()),
        blob_field(4, screen_size.encode()),
    )
