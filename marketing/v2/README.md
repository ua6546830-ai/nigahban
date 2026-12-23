# marketing/v2 — the films

Two vertical films for Nigahban, built here rather than assembled from stock.
Everything in this folder is deterministic: the same commands produce the same
bytes, and there is no editor project to lose.

```
script/reel-a.txt      the words, 13 lines
script/reel-b.txt      the words, 12 lines
vo.py                  Kokoro-82M -> per-line wav + per-WORD timestamps
sfx.py                 the mix: music bed, room tone, sound design, VO duck
world.js               the Three.js stage — one instanced mesh of 2,600 cubes
ui.js                  the phone screen and the referral card, drawn as canvas
type.css               the kinetic-type design system
reel.js                the composition engine: word timestamps -> frame
reel-a.html            film A's spec: vector ledger, camera, formations, cues
reel-b.html            film B's spec
shoot3.js              headless Chromium + WebGL -> ffmpeg, no frames on disk
encode.sh              mux picture and mix
COPY.md                captions, LinkedIn posts, claim provenance
```

## Build

```bash
python3 vo.py reel-a          # -> vo/reel-a/*.wav, vo/reel-a.wav, vo/reel-a.vo.json
python3 sfx.py reel-a         # -> out/reel-a.audio.wav
node shoot3.js reel-a         # -> out/reel-a.mute.mp4
./encode.sh reel-a            # -> out/nigahban-reel-a-*.mp4
```

`node shoot3.js reel-a --probe 0.4,18,41` writes stills instead of a film,
which is how every framing decision in here was actually checked.

## The three rules this version is built on

**1. Everything is a pure function of `t`.**
No `@keyframes`, no `requestAnimationFrame`, no `Date.now()`, no tween library
holding state. `window.render(t)` positions every word and every cube from
scratch. Seek to 19.4 s twice and you get identical pixels, which is the only
reason a frame-by-frame renderer can work at all.

**2. The type is cut to the voice, not to a guess.**
Kokoro returns a start and end time for every word it says. `vo.py` writes
those into `*.vo.json` and `reel.js` gives each word its own DOM element that
begins moving 120 ms before its syllable is spoken. Re-record the script and
the whole film — camera, formations, sound cues — re-times itself, because
every cue is addressed as `(line, word)` and never as a number of seconds.

**3. One current, and one carrier.**
Out of the motion doctrine: the film picks a single direction (LEFT) and every
ordinary cut uses it — content leaves to the left still travelling left and
the next shot enters from the right already moving. The reserved vectors are
spent once each and the ledger is written at the top of each HTML file. The
carrier across almost every cut is literal: the same 2,600 cubes morph between
an iris, a crowd, a corridor, a far shell and a spiral. Nothing is destroyed
and rebuilt, so the eye is following objects rather than watching scenes get
replaced. In film B the paper slip is a second carrier: it arrives as a dead
end with two em-dashes on it and the same slab fills in at the end.

## The sound

The first version had a whoosh. This one has a bed and a room under every
frame, and the design layer is placed on the frames the picture actually cuts
on. All of it is synthesised in `sfx.py` with numpy and scipy — no samples, no
library, nothing to licence:

- **music** — four sections, one per chapter, each on its own chord. Sub, pad,
  pluck arpeggio, kick on 1 and 3, an offbeat tick at the edge of hearing.
- **room tone** — `void` for the inside of an eye, `open` for the country,
  `room` (with a 100 Hz fridge hum in it) for the pharmacy counter.
- **design** — impacts built in three parts (transient, body, sub), risers
  into each hard cut, a sub drop on the blackout, a two-part mechanical
  shutter on the photograph, a resonant sweep for the scan that walks *down*
  the band rather than whooshing up it, a tick per row the app fills in, and a
  reversed swell into a stacked fifth on the end card.
- **the voice ducks everything** — a real sidechain with lookahead, 0.60 depth
  on the bed and 0.22 on the design layer, then saturation and a lookahead
  limiter at −0.5 dBFS.

## What was checked, and how

| | reel A | reel B |
| --- | --- | --- |
| hook score (`ig-reel/hookscore.py`) | 80.0 STRONG | 75.8 STRONG |
| caption linter (`ig-caption/caption.py`) | READY | READY |
| humanizer (`li-human/detect.py`), IG caption | 71.9 PASS | 81.5 PASS |
| humanizer, LinkedIn post | 94.2 PASS | 92.4 PASS |
| hashtags | 5 | 5 |
| asks | 1 | 1 |

Framing was checked against the Reels safe box — nothing that has to be read
sits above y=230 or below y=1450, and the right 230 px stays clear of the
action rail. Type that shares a frame with the phone or the referral card is
set in the `tight` size and moved to the top of the safe box, so the product
and the sentence never land on each other.

## Why Kokoro and not a hosted voice

It runs on CPU in this container, it is the most natural English voice
reachable from here, and — the part that decided it — it returns word
timestamps. A hosted TTS that returns only audio would have meant guessing
when each word lands, which is exactly what made the first version look
automated. `VOICE` at the top of `vo.py` is one edit: `af_heart`, `am_fenrir`
and `bm_george` are all installed.

The brand name is not in the G2P dictionary, so `PRON` in `vo.py` gives it an
IPA spelling once. Without that the synthesiser throws.

— Dr Uzair Ahmad, Pharm.D
