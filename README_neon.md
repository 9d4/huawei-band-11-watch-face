# Neon Roman face for HUAWEI Band 11 (HWHD14, 286x482)

Build the current face (v9):
    python3 build_neon.py --month-code 51 --weekday-code 52
    -> dist/neon.hwt, dist/neon-preview.png, dist/neon-aod-preview.png

Verified on a real Band 11
- Hand layers: the band rotates the image about its in-image pivot and puts that
  pivot at the CENTRE of the layer rect (rect centre = rotation centre on screen).
- Number layers: x is an anchor. align 0 = starts at x, 1 = centred on x, 2 = ends at x.
  The `defaults` field does NOT zero-pad.
- Codes: 17 = day (single value, 3 today), 29/30/31 = date/yesterday/tomorrow raw,
  51 = month (12), 52 = weekday (Thu=4), 59-64 = hour12/min/sec digits, 83/84 = minute digits.
- Day is shown with one picture per value ("00".."31") picked by code 29 (needs a check on the 10th).

Probes (keep them SMALL; an 80-layer probe froze the band)
    python3 build_probe_list.py 16,17,29,30,31 name     # explicit code list
    python3 build_probe_align.py                        # align/default test
    python3 build_probe_codes.py START                  # 80 codes - too heavy, avoid

Font: Zen Maru Gothic Bold (hwface/fonts, SIL OFL; licence included).
Fallback if v9 misbehaves: use the right-aligned number (code 17) from v7.
