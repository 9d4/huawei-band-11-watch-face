# watch face for the Huawei Band 11

Create custom watch face without Theme Studio. This project is fully vibe-coded. 

Everything is drawn by `hwface/draw.py`, so colours, geometry and sizes are a few
constants rather than an opaque project file.

## Build

```sh
python3 build.py                  # dist/analog.hwt + previews
python3 build.py --probe          # dist/probe.hwt: minimal digital face, see below
python3 build.py --no-weather --no-aod
python3 check.py dist/analog.hwt  # structure dump, picture use, AOD lit percentage
python3 check.py dist/analog-preview.png   # preview as text art
```

Requires Pillow only. Fonts come from Liberation Sans (fallback DejaVu); the device fonts
used inside the face itself are Huawei's own and are referenced by code.

## Install (Gadgetbridge)

1. **Install `dist/probe.hwt` first.** It is a deliberately boring digital face that uses
   only constructs already proven on Huawei bands. If it shows up, the container, screen
   code and picture format are right for your firmware; if it does not, nothing else will.
2. Then install `dist/analog.hwt` and look at the hands.
3. Huawei Health cannot import faces, and the band has to be paired with Health *before*
   Gadgetbridge: see <https://gadgetbridge.org/basics/pairing/huawei-honor-pairing/>.
   Pair in Health → disable Health → pair in Gadgetbridge with the Huawei account ID →
   install faces from storage → re-enable Health.
4. Every upload becomes a new entry in the band's face list with a random name
   (`<9 digits>_1.0.0`). If the band still shows the old face, you are probably looking at
   the old entry — switch faces in the band's list, not in Gadgetbridge.
5. A firmware update removes custom faces. Keep the `.hwt` files.

## Files

| Path | What |
|---|---|
| `build.py` | CLI: builds the face, previews and cover art |
| `check.py` | structural checks and a text render of a preview |
| `hwface/hwt.py` | `.hwt` zip and `watchface.bin` encoder, with a read-back parser |
| `hwface/proto.py` | protobuf writer for the layout (`TemplateWatch2`) |
| `hwface/parse.py` | layout reader, used by `check.py` |
| `hwface/draw.py` | the artwork: dial, hands, digits, weather icons |
| `hwface/design.py` | the layout: what goes where, which value code feeds it |
| `hwface/preview.py` | renders the face at a sample time for the preview images |
| `docs/FORMAT.md` | the format as understood, with sources |

## Sources

The format was reconstructed from public reverse-engineering work, not from Huawei:

* <https://github.com/404foundOwO/huawei-watchface-editor> — layout field numbers, screen
  table, value codes, Theme Studio limits.
* <https://github.com/dotMavriQ/hammerbird> — value codes and container `dataType` values
  checked on a Band 9.
* <https://github.com/noname-03/huawei-band10> — binary header, FAT, RLE codec.
* <https://codeberg.org/Freeyourgadget/Gadgetbridge> — upload path and the screen table
  that lists `HWHD14` as `482*286`.
