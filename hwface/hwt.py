"""`.hwt` container and `watchface.bin` encoder.

watchface.bin layout (little endian):

    u16 2 | u16 layout length | u32 picture table length | u32 data length | u32 0
    layout (protobuf)
    table   (u32 offset, u32 length) per picture, offsets from the start of data
    data    b"UUUU\\x01\\x00\\x00\\x01" then the pictures

Picture:

    u16 0x2345 | u16 format (0x8888 BGRA) | u16 width | u16 height | words

Pixels are RLE-compressed on 32-bit words: 0x23456789, value, count is a run of
four or more; everything else is literal.
"""

import struct
import zipfile

MAGIC = 0x2345
BGRA = 0x8888
MARKER = 0x23456789
PREAMBLE = b"UUUU\x01\x00\x00\x01"


class Picture:
    def __init__(self, w, h, bgra):
        assert len(bgra) == w * h * 4, "picture size mismatch"
        self.w, self.h, self.raw = w, h, bgra

    @classmethod
    def from_rgba(cls, w, h, rgba):
        """Straight alpha; fully transparent pixels are stored as zeroes."""
        out = bytearray(w * h * 4)
        for i in range(w * h):
            if not rgba[i * 4 + 3]:
                continue
            out[i * 4 : i * 4 + 4] = rgba[i * 4 + 2 : i * 4 + 4] + rgba[i * 4 : i * 4 + 2]
        return cls(w, h, bytes(out))

    def rgba(self):
        out = bytearray(self.raw)
        for i in range(self.w * self.h):
            b, g, r, a = out[i * 4 : i * 4 + 4]
            out[i * 4 : i * 4 + 4] = bytes((r, g, b, a))
        return bytes(out)


def _words(data):
    return list(struct.unpack("<%dI" % (len(data) // 4), data))


def rle(raw):
    """Compress 32-bit words; the band's decoder is the inverse of this."""
    words = _words(raw)
    out = []
    i = 0
    while i < len(words):
        w = words[i]
        j = i
        while j < len(words) and words[j] == w:
            j += 1
        n = j - i
        if n >= 4 or w == MARKER:
            out += [MARKER, w, n]
        else:
            out += [w] * n
        i = j
    return struct.pack("<%dI" % len(out), *out)


def build_bin(layout, pictures):
    body = [PREAMBLE]
    table = bytearray()
    offset = len(PREAMBLE)
    for pic in pictures:
        packed = rle(pic.raw)
        table += struct.pack("<II", offset, 8 + len(packed))
        body.append(struct.pack("<HHHH", MAGIC, BGRA, pic.w, pic.h))
        body.append(packed)
        offset += 8 + len(packed)
    data = b"".join(body)
    head = struct.pack("<HHIII", 2, len(layout), len(table), len(data), 0)
    return head + layout + bytes(table) + data


def parse_bin(blob):
    """Inverse of build_bin; used to check what we wrote."""
    version, layout_len, table_len, data_len, _ = struct.unpack("<HHIII", blob[:16])
    assert version == 2, "bad version"
    layout_end = len(blob) - table_len - data_len
    assert layout_end == 16 + layout_len, "layout length disagrees with the header"
    layout = blob[16:layout_end]
    data = blob[layout_end + table_len :]
    assert len(data) == data_len, "data length disagrees with the header"
    assert data[:8] == PREAMBLE, "bad picture data preamble"
    pictures = []
    for i in range(table_len // 8):
        off, size = struct.unpack("<II", blob[layout_end + i * 8 : layout_end + i * 8 + 8])
        chunk = data[off : off + size]
        magic, fmt, w, h = struct.unpack("<HHHH", chunk[:8])
        assert magic == MAGIC and fmt == BGRA, "bad picture %d" % (i + 1)
        words = []
        body = chunk[8:]
        n = 0
        while n < len(body):
            (word,) = struct.unpack("<I", body[n : n + 4])
            if word == MARKER:
                (value, count) = struct.unpack("<II", body[n + 4 : n + 12])
                words += [value] * count
                n += 12
            else:
                words.append(word)
                n += 4
        raw = struct.pack("<%dI" % len(words), *words)
        assert len(raw) == w * h * 4, "picture %d decodes to the wrong size" % (i + 1)
        pictures.append(Picture(w, h, raw))
    return layout, pictures


DESCRIPTION = """<?xml version="1.0" encoding="UTF-8"?>
<HwTheme>
  <title>{title}</title>
  <title-cn>{title}</title-cn>
  <author>{author}</author>
  <designer>{author}</designer>
  <screen>{screen}</screen>
  <version>{version}</version>
  <font>Default</font>
</HwTheme>
"""


def write_hwt(path, layout, pictures, *, title, author, screen, version, cover, icon):
    bin_ = build_bin(layout, pictures)
    parse_bin(bin_)  # never write something we cannot read back
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "description.xml",
            DESCRIPTION.format(title=title, author=author, screen=screen, version=version),
        )
        z.writestr("com.huawei.watchface", bin_)
        z.writestr("preview/cover.jpg", cover)
        z.writestr("preview/icon_small.jpg", icon)
    return bin_
