# The Huawei watch face format, as used here

Reconstructed from public reverse-engineering work (see the README for sources), not from
Huawei. Everything below is what this generator writes and reads back.

## Package

`.hwt` is a zip:

| File | Note |
|---|---|
| `description.xml` | `HwTheme` root, title, author, `<screen>HWHD14</screen>`, version |
| `com.huawei.watchface` | the binary (older faces: a zip holding `watchface.bin`; both work) |
| `preview/cover.jpg`, `preview/icon_small.jpg` | pictures for the phone's face list |

Optional in real faces: `hashCode` (SHA-256 list) and `ability.xml` (bit masks of the data
the face uses). Gadgetbridge sends only `com.huawei.watchface` to the band and neither file
is required to install.

Screen codes seen in the wild: `HWHD07` = 194 × 368 (Band 6–10), `HWHD14` = 286 × 482
(Band 11). Gadgetbridge's table lists `HWHD14` as `482*286` (height × width).

## watchface.bin

Little endian:

```
u16 2 | u16 layout length | u32 picture table length | u32 data length | u32 0
layout (protobuf)
table   (u32 offset, u32 length) per picture, offsets from the start of data
data    b"UUUU\x01\x00\x00\x01" + pictures
```

Picture:

```
u16 0x2345 | u16 format | u16 width | u16 height | pixels
```

`0x8888` = BGRA, straight alpha, 32-bit; `0xF565` = RGB565 (used by some faces). Pixels are
RLE-compressed on 32-bit words: `0x23456789, value, count` is a run of four or more, anything
else is a literal word. A row of a picture is padded to a whole number of words.

The layout refers to pictures by a 3-character name: `"001"` is the first picture.

## Layout (protobuf, TemplateWatch2)

```
TemplateWatch2
  f1 repeated Group
  f2 titleEn, f3 titleCn, f4 screenSize ("286x482")

Group
  f1 label      0 background, 1 time, 2 date, 3 widgets
  f2 0
  f5 repeated Layer
  f8 repeated Container

Layer
  f1 index, f2 drawType
  f3 text        rect f1, colour f2 (r,g,b,a), font f3, align f4, valueType f5, ambient f7
  f4 image       name f1, position f2, ambient f5
  f5 selected    names f1 (one per value), position f2, valueType f3, ambient f6
  f6 combined    names f1, defaults f2, position f3, align f4, valueType f5, resSign f6, ambient f13
  f8 hand        name f1, rect f2, pivot f3, from f4, to f5, valueType f6, ambient f9

Container (widget)
  f1 index, f2 0, f5 rect, f6 repeated Layer, f8 dataType
```

Draw types: 0 text, 1 image, 2 selected (picture chosen by value), 3 combined (a number
built from digit pictures), 5 hand, 6 progress bar, 7 arc.

`ambient`: field absent or 0 = normal screen, 1 = AOD only, 2 = both.

A hand's picture points at twelve o'clock and turns around the `pivot` point, which is given
in screen coordinates. `from`/`to` are the angles it sweeps for a full range (0 → 360 here).
A combined number is placed by its top-left corner when `align` is 0, and by its centre when
`align` is 1; `defaults` supplies the pictures for leading positions (zero, then blank).

## Value codes (valueType)

Used by this face: 4 temperature, 9 battery %, 17 day of month, 53 weather icon,
150 hour hand (12 h), 153 minute hand, 231 weekday name.

Others seen in the spec and in working faces: 0 steps, 1 calories, 2 heart rate, 51 month
(1–12, 13 pictures), 52 weekday (1 = Monday … 7 = Sunday, 8 pictures), 54 battery level
(11 pictures), 59–62 hour/minute digits, 63–64 second digits, 20/21 temperature max/min,
142 sleep (text only), 26 stress.

Weather icon: the phone sends an icon byte (0 = sunny, 1 = cloudy, 2 = overcast, 3 = showers,
4 = thunderstorms, … 0x35 = hazy); a selected layer picks picture *n* from its list for that
byte. This generator supplies 54 icons so any byte the phone sends has a picture.

## Always-on display

Layers with `ambient` 1 or 2 draw on the always-on screen; the rest only when the wrist turns.
Huawei's budget is 20 % of the panel lit (10 % on Watch Fit / Watch D); this face's AOD
background is 3.4 %. A face with no AOD layers gets the band's generic always-on screen.

## Limits

From Theme Studio for the 194 × 368 bands: 25 layers, ~780 KB of pictures, 800 KB file. The
Band 11 limits are not documented; this face is 60 KB, 83 pictures, 11 layers.
