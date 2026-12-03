"""Read a watchface layout back into elements (the inverse of proto.py)."""


def varint(b, i):
    v = s = 0
    while True:
        x = b[i]
        i += 1
        v |= (x & 0x7F) << s
        if not x & 0x80:
            return v, i
        s += 7


def fields(b):
    i, out = 0, []
    while i < len(b):
        key, i = varint(b, i)
        f, wt = key >> 3, key & 7
        if wt == 0:
            v, i = varint(b, i)
            out.append((f, wt, v))
        elif wt == 2:
            n, i = varint(b, i)
            out.append((f, wt, b[i : i + n]))
            i += n
        elif wt == 5:
            out.append((f, wt, b[i : i + 4]))
            i += 4
        else:
            raise ValueError("wire type %d (field %d)" % (wt, f))
    return out


def all_of(b, f):
    return [v for ff, wt, v in fields(b) if ff == f]


def one(b, f, default=None):
    for ff, wt, v in fields(b):
        if ff == f:
            return v
    return default


def point(b):
    return (one(b, 1, 0), one(b, 2, 0))


def rect(b):
    return (one(b, 1, 0), one(b, 2, 0), one(b, 3, 0), one(b, 4, 0))


KINDS = {3: "text", 4: "image", 5: "digit", 6: "number", 8: "hand", 9: "bar", 10: "arc"}
AMBIENT = {3: 7, 4: 5, 5: 6, 6: 13, 8: 9, 9: 6, 10: 12}


def _images(body):
    return [int(v) - 1 for v in all_of(body, 1) if isinstance(v, bytes)]


def layer(buf):
    content = [(f, v) for f, wt, v in fields(buf) if wt == 2 and f in KINDS]
    if not content:
        return None
    f, body = content[0]
    kind = KINDS[f]
    el = {"index": one(buf, 1), "draw_type": one(buf, 2), "kind": kind, "ambient": one(body, AMBIENT[f])}
    if kind == "text":
        el.update(rect=rect(one(body, 1)), font=one(body, 3), align=one(body, 4), source=one(body, 5))
        colour = one(body, 2)
        el["color"] = tuple(one(colour, i, 0) for i in (1, 2, 3, 4)) if colour else None
    elif kind == "image":
        el.update(images=_images(body), x=point(one(body, 2))[0], y=point(one(body, 2))[1])
    elif kind == "digit":
        el.update(images=_images(body), x=point(one(body, 2))[0], y=point(one(body, 2))[1], source=one(body, 3))
    elif kind == "number":
        el.update(
            images=_images(body),
            defaults=[int(v) - 1 for v in all_of(body, 2) if isinstance(v, bytes)],
            x=point(one(body, 3))[0],
            y=point(one(body, 3))[1],
            align=one(body, 4),
            source=one(body, 5),
            sign=one(body, 6) or None,
        )
    elif kind == "hand":
        el.update(
            images=_images(body),
            rect=rect(one(body, 2)),
            pivot=point(one(body, 3)),
            from_angle=one(body, 4),
            to_angle=one(body, 5),
            source=one(body, 6),
        )
    return el


def elements(layout):
    out = []
    for f, wt, g in fields(layout):
        if f != 1 or wt != 2:
            continue
        label = one(g, 1)
        for ff, wwt, v in fields(g):
            if ff == 5:
                el = layer(v)
                if el:
                    el["group"] = label
                    out.append(el)
            elif ff == 8:  # widget container
                box = rect(one(v, 5))
                data_type = one(v, 8)
                for fff, w, child in fields(v):
                    if fff == 6:
                        el = layer(child)
                        if el:
                            el.update(group=label, container=box, data_type=data_type)
                            out.append(el)
    return out


def titles(layout):
    def text(f):
        v = one(layout, f)
        return v.decode() if isinstance(v, bytes) else v

    return {"title": text(2), "title_cn": text(3), "screen_size": text(4)}
