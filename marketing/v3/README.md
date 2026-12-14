# Nigahban — films and feed, v3

Built to the brand kit (*Uzair video studio*), not to a mood. v2 is in
`../v2` and is superseded: it was a procedurally-built 3D world, which the
kit records as the one thing he rejects.

## What is here

| File | What it is |
|---|---|
| `out/nigahban-reel-a-your-eyes-will-not-warn-you.mp4` | Reel A, 1080×1920, 42.7 s, 27 shots |
| `out/nigahban-reel-b-we-stopped-at-the-number.mp4` | Reel B, 1080×1920, 40.3 s, 25 shots |
| `out/carousel/01.png` … `10.png` | The carousel, 1080×1350 at 2× |
| `copy/` | Captions and LinkedIn posts, linted |

## The rules this was built to

Straight out of the kit, and each one is checkable in the output.

- **Cuts every 1 to 2 seconds.** Reel A cuts every 1.50 s (min 1.09, max 2.52).
  Reel B every 1.51 s (min 0.88, max 2.33). The renderer prints these.
- **Word-synced captions with keyword boxes.** The rail is driven by the
  voiceover's own per-word timestamps, not by a guess. A word marked
  `punch` in `vo.py` gets the blue box.
- **UI cards, typing, cursor clicks, counters, blur transitions.** Every one
  of those is a shot kind in `film.js`. The cursor's travel is computed from
  the button's measured position, so it lands on the button.
- **A sound effect on every event.** The mixer does not read a hand-written
  cue sheet. It reads the film's own edit decision list — `out/<name>.edl.json`,
  written by the renderer — and derives a sound from every shot, every cut,
  every counter tick, every card row, every dot. A cut cannot exist without a
  sound on it, because the cut list *is* the cue list.
- **−14 LUFS.** Two-pass `loudnorm=I=-14:TP=-1`. Measured out: −13.8 LUFS,
  −1.6 dBTP (reel A), −13.8 / −1.5 (reel B).
- **His own character art, exactly as drawn.** `mascot/*.webp`, placed and
  scaled, never redrawn, never rebuilt in 3D. Nothing in either film is a
  procedural character.
- **JetBrains Mono for labels.** Every timeline tag, counter, bar label and
  card value. It is a system font here, so no webfont ships.

## How a film is put together

A film is a **cut list**, not a camera move. `reel-a.html` and `reel-b.html`
are nothing but that list: start time, kind, content, vector, polarity.
`film.js` turns it into `window.render(t)`, a pure function of time — no
`requestAnimationFrame`, no CSS keyframes, no `Date.now()`. Playwright seeks
and screenshots.

What crosses a cut is momentum, not pixels. There is no dissolve anywhere
and no frame where two shots overlap. Every shot leaves moving **left** and
the next arrives already moving left, entered mid-flight. Two other vectors
are spent deliberately: `up` on conclusions, `z` on arrivals. Each file's
header carries its vector ledger.

Every shot also carries a slow linear pull for its whole life, so no frame
is a repeat of the one before it — a camera with intent, not an idle wobble.

## Rebuilding it

```bash
python3 vo.py reel-a            # Kokoro, per-word timestamps -> vo/reel-a.vo.json
node shoot.js reel-a --probe 0.9,4,12   # stills first. Always look before rendering.
node shoot.js reel-a            # -> out/reel-a.mute.mp4 and out/reel-a.edl.json
python3 mix.py reel-a           # -> out/reel-a.audio.wav at -14 LUFS
./encode.sh reel-a              # -> out/nigahban-reel-a-*.mp4
node shootcards.js              # -> out/carousel/*.png, with a fit report
python3 sheet.py reel-a         # contact sheet of whatever was probed
```

About 4 minutes a reel at 30 fps on this container. The bottleneck is the
screenshot, not the drawing.

## Honest notes

- **The spoken hooks were rewritten until they scored.** The first cut
  opened on *"You will not feel your eyes going blind"* (48.6, thin on
  specificity) and *"We solved diabetic blindness in 2016"* (48.2, thin on
  stakes). `hookscore.py` now gives both openings **83.0 STRONG**:

  > Three stages into blindness, your eyes still feel perfectly normal. Yours too.

  > Ten years ago diabetic blindness became preventable. Your street never found out.

  Changing line 1 changes everything downstream, because the edit is timed to
  the voice: the voiceover was rebuilt, every shot time shifted by the new
  line starts, two shots added to each opening to keep the 1.5 s cut rhythm,
  and the music bed's section times moved with the lines. The hook cards on
  frame one were re-cut to match (*3 of 5 stages gone · still no symptom*,
  *90.3% · JAMA 2016 · never delivered*).
- **Chatterbox is not in this container** (`~/.venv-tts` does not exist), so
  the voice is Kokoro `am_michael` directly, which is the reference voice
  Chatterbox would have been conditioned on anyway.
- **Every number on screen is sourced.** 90.3% sensitivity, 98.1%
  specificity and 128,175 images are Gulshan et al., JAMA, December 2016.
  31.4% adult prevalence and 34.5 million adults are the IDF Diabetes Atlas.
  0.911 referable AUC, 0.961 sight-threatening AUC and 89.3% conformal
  coverage are this repo's own numbers on 7,026 held-out eyes, written by
  `src/finalize.py` into `reports/evaluation.json`. Rs 0 is
  what a charitable eye unit charges. Nothing is invented.
