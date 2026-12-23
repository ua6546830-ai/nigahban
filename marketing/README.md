# Nigahban — social design system and distribution pack

> **`marketing/v3/` supersedes everything below, v2 included.** v3 is built
> to the brand kit: cuts every 1 to 2 seconds, word-synced captions with
> keyword boxes, UI cards, typing and cursor clicks, counters, his own
> character art exactly as drawn, a sound effect on every event, and
> −14 LUFS. v2 was a procedurally-built 3D world, which the kit records as
> the one thing he rejects; it is kept only as working history. Read
> `marketing/v3/README.md`.

Everything in this folder renders from source. No frame, board or soundtrack
here was drawn by hand, which means a wrong number is a one-line fix and a
re-run, not a redesign.

Credit: **Dr Uzair Ahmad, Pharm.D** · uzair-portfolio-murex.vercel.app · @dr.uzair.m.ahmad

---

## The one rule

**Every piece is a pure function of `t`.** A page defines `render(t)` and
`TOTAL`; given a time in seconds it paints exactly one frame, and painting
the same `t` twice gives the same pixels.

That is why there is not one CSS `@keyframes`, `requestAnimationFrame` loop
or `Date.now()` in this folder. A frame renderer seeks to an arbitrary time,
and CSS animation cannot be asked where it would have been. The payoff: the
browser preview, a PNG still and an MP4 frame are the same thing, a render
can be stopped and resumed, and a cut can be re-timed without re-recording.

---

## Files

| File | What it is |
|------|------------|
| `ds.css` | the design system: tokens, two canvases, the element library |
| `ds.js` | motion primitives — `seg`, `hold`, `rise`, `pop`, `words`, `countUp`, `draw`, `scan`, `float`, `ticks` |
| `reel-01.html` | reel 01, *One in three* — 22.0 s |
| `reel-02.html` | reel 02, *The slip of paper* — 24.0 s |
| `gen_carousel.py` | writes `carousel-02.html`, eight 1080×1350 artboards |
| `shoot.js` | renders a `render(t)` page to a folder of frames |
| `cards.js` | renders every `.stage` on a page to its own PNG, and fit-checks each board |
| `bed.py` | synthesises the music bed: pad, pulse, risers on the cuts, chimes on the accents |
| `encode.sh` | frames + bed → a posting-ready MP4 |
| `COPY.md` | the captions, the LinkedIn posts, the alt text, the posting order |
| `fonts/`, `mascot/`, `img/` | the woff2 files, the six mascot poses, the retina still |
| `out/` | the deliverables |

---

## The system

### Colour

| Token | Hex | Use |
|-------|-----|-----|
| `--blue` | `#3F6DFF` | the brand. Chips, rules, figures, the scan line |
| `--blue-deep` | `#2346C9` | the same blue on paper, where the light one fails contrast |
| `--blue-light` | `#7EA2FF` | figures and eyebrows on dark |
| `--paper` | `#F1F1EF` | the light artboard. Not white — white glares in a feed |
| `--ink` | `#0A0D15` | the dark artboard |
| `--ink-soft` / `--on-dark-soft` | `#5B6275` / `#9AA6C4` | body copy |
| `--red` `--amber` `--green` | `#E0413B` `#E89B3C` `#16A34A` | triage only, never decoration |

Dark boards carry `--deep`, a radial from `#1C2C5A` at the top right into
`#0A0D15`, so a full-bleed field reads as lit rather than flat.

### Type

Poppins for anything that is said loudly (800 for figures and the mega line,
700 for heads, 600 for eyebrows). Inter for anything that is read (400–600).
Playfair Display italic for exactly one emphasised word per board — it is the
house accent and it stops working the moment there are two. Noto Nastaliq
Urdu for Urdu, at a line-height of about 2, which Nastaliq needs and Latin
does not.

Four sizes on a reel, five on a carousel. Emphasis is weight, italic or
colour — never a new size.

### Canvas

Two, and only two: `1080×1920` (`.stage.reel`) and `1080×1350` (`.stage.card`).
Fixed canvases are what make the renderer deterministic.

Reel scenes keep `184px` clear at the top for the chip and counter, and
`178px` at the foot for the credit line. Carousel boards put their content in
an absolutely positioned `.card-body` at `top:188px`, and `cards.js` fails any
board whose body comes within 16px of the footer.

### Elements

`.chip` the mark and wordmark · `.ticks` the five progress bars · `.frame`
with four corner brackets and `.scanline` / `.scanveil` · `.grid` the machine
overlay · `.verdict` the triage pill · `.badge` a figure over its caption ·
`.offline` the struck-through wifi arc · `.dots` the hundred-dot field ·
`.log` a tool-call line · `.refcard` the referral card · `.srow` a figure and
its description · `.mascot` · `.vignette`.

The mascot appears on the cover and the close, and on at most one board in
between. On every board he is wallpaper.

---

## Rebuilding

```bash
# previews: a handful of moments, not the whole film
node shoot.js reel-01.html /tmp/pv 30 --at 3.6,7.9,11,13.2,16.2,20.3

# the full render, then the sound, then the file
node shoot.js reel-01.html frames/r1 30
python3 bed.py 22.0 out/reel-01-bed.wav 4.2,9.1,14.6,18.4 12.2,19.0
./encode.sh nigahban-reel-01-one-in-three frames/r1 out/reel-01-bed.wav

# the carousel
python3 gen_carousel.py && node cards.js carousel-02.html out/carousel-02 1
```

`bed.py` takes the duration, the output, the scene cuts (a riser lands before
each) and the accent times (a chime). `cards.js` prints the spare height under
every board; fix anything that says *overflows*.

Rendering is CPU-bound and competes with model training. A 22-second reel is
660 frames and takes about two minutes on an idle box.

---

## What is claimed, and on whose authority

Every figure used in these assets is one already sourced in the pitch deck:

- 34.5M adults with diabetes, 31.4% age-standardised prevalence, first in the
  world — IDF Diabetes Atlas, 11th edition, 2025.
- More than seven in ten never examined — clinic-based screening-gap studies
  indexed in PMC.
- About 15 ophthalmologists per million, ~3,500 nationally — SEVA Foundation
  Pakistan country fact sheet.
- 90.3% sensitivity / 98.1% specificity — Gulshan V, et al. JAMA 2016;316(22).
- Referral adherence reported as suboptimal in South Asia, with no Pakistani
  figure published — JMIR Formative Research, 2025.
- ~80,000 pharmacies — contested in the sources (estimates run 40k–80k) and
  flagged as such wherever it appears. To be verified against the DRAP registry.

The model's own test metrics are deliberately **absent** from all three
assets until the final training run lands. `17 MB`, `0.47 s` and the 90%
conformal target are engineering facts, not performance claims.
