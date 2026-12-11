# brand/ — Uzair Ahmad's system, as used here

Taken from the existing Rx Decoded, Desi Dawai Myths, Beyond the Counter and
Build in Public carousels, so this set sits beside them rather than beside
itself.

| | |
|---|---|
| Brand blue | `#3F6DFF` — eyebrows, the cross chip, the big numbers, links |
| Deep blue | `#2346C9` |
| Light blue (on dark) | `#7EA2FF` |
| Off-white ground | `#F1F1EF` |
| Near-black ground | `#0A0D15`, with a blue radial glow from the top right |
| Ink | `#10131C` · muted `#5B6275` |
| Ink on dark | `#E8ECF6` · muted `#9AA6C4` |
| Flag red / tick green | `#E0413B` / `#16A34A` |

**Type.** Poppins 600/700/800 for titles and the series name. Inter 400/500/600
for body. Playfair Display italic 700, in blue, for exactly one emphasised word
a slide — never two. Noto Nastaliq Urdu for Urdu.

**Furniture.** Blue 52 px rounded-square chip with a white medical cross, then
the series name, top left. `n/8` top right. `Uzair Ahmad · Pharm.D` bottom left,
`@dr.uzair.m.ahmad` bottom right (`Swipe →` on the cover). Frame 1080 × 1350,
padding 78 / 88 / 76.

**Mascot.** The real library, not the two files scraped off the portfolio
site. These come from Uzair's "Uzair video studio" artifact, where they were
cut out properly: upscaled 4× with Real-ESRGAN, background removed with
rembg's `birefnet-general`. All six are 520 px tall, RGBA, in `mascot/`:

| pose | size | reads as |
|---|---|---|
| `present.webp` | 344 × 520 | arms open, lab coat — the cover |
| `wave.webp` | 244 × 520 | waving — the sign-off |
| `tablet.webp` | 233 × 520 | reading a device |
| `ai.webp` | 288 × 520 | holding an AI hologram, black hoodie — for dark boards |
| `point-right.webp` | 304 × 520 | pointing at the next thing |
| `idea.webp` | 237 × 520 | finger up, mid-sentence |

The character is identity-locked and is used exactly as drawn — never
recoloured, never ghosted back, never procedurally rebuilt. Chibi 3D
collectible style: curly dark hair, thin moustache and goatee, white lab coat
with a blue cross badge, navy polo, navy cargo trousers, white-and-blue
sneakers, black smartwatch.

He appears on the cover and the close only. Slides 2–7 carry the argument and
measure full to the pixel; a figure on any of them would cost a point of it.
He never covers a word.

All six are uploaded to the carousel artifact as assets and referenced by their
`/_blob/` urls through the `POSE` dict in `gen.py`.
