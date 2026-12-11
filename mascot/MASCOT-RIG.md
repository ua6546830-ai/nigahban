# Uzair's mascot — the cute rig

A reusable animation resource built on Uzair Ahmad's own character art. It
makes him **bigger-eyed, softer and alive** without redrawing him, and it is
meant to be lifted straight into the next project.

Everything here is deterministic: given a time `t`, the rig returns exactly
one frame. Nothing depends on how fast the machine is, so a render on a loaded
box matches a render on an idle one, frame for frame.

---

## 1. What this is, and what it deliberately is not

The studio playbook records two decisions Uzair already made:

> Rejected: procedurally built 3D mascots ("generic AI slop").
> Always use **his own character art**, exactly as drawn.

So this rig **does not generate a character.** There is no Blender scene, no
procedural figure, no model-generated face. There is one measured edit to the
art he already owns, and a motion layer on top of it.

| | |
|---|---|
| Source art | his own, from the `Uzair video studio` artifact |
| Edit made | eye size only, ×1.28 |
| Untouched | hair, face shape, skin, lab coat, palette, pose, silhouette |
| Motion | blink, breathe, tilt — computed, not drawn |
| 3D | none. This is a 2D rig on raster art |

**Why no Blender.** A true 3D rebuild would mean re-modelling the character,
and that is the thing that was rejected. It would also need a GPU, which the
build container does not have. A 2D rig on the real art gets the "alive and
adorable" result and keeps the face exactly his.

---

## 2. The cute edit

One change moves a figure from *cartoon adult* to *adorable*: the eyes.

```
scale factor  1.28
method        lift an ellipse around each eye, resample with Lanczos,
              feather it back into the face over 6 px
preserved     the catchlight scales with the eye, so it stays in proportion
```

**Why 1.28.** 1.2 is not worth doing — nobody notices. 1.4 crosses into
uncanny: the brow gets eaten and the face reads as surprised rather than
friendly. 1.28 is the largest step that still leaves the brow line intact on
every pose.

Run it with:

```bash
python3 cuteify.py          # src/*.webp  ->  cute/*.webp  + rig.json
```

### Adding a new pose

1. Drop the cut-out in `src/<name>.webp`.
2. Crop the face and overlay a pixel grid to read the eye centres:
   ```python
   im = Image.open("src/<name>.webp"); c = im.crop((0, 80, im.width, 180))
   # upscale 4x, draw a line every 20 px in x and every 10 px in y
   ```
3. Add `"<name>": [(cx, cy, rx, ry), (cx, cy, rx, ry)]` to `EYES` in
   `cuteify.py` — viewer's left eye first.
4. Re-run. Check the result: if a lid colour in `rig.json` comes back dark
   (anything under roughly `#A0`), the coordinates are wrong — the sampler hit
   hair or moustache instead of cheek.

---

## 3. The poses

All cut-outs are 520 px tall, RGBA, background removed. Cut-out pipeline from
the studio playbook: Real-ESRGAN `x4plus_anime_6B` upscale, then rembg
`birefnet-general`.

| pose | size | reads as | good for |
|---|---|---|---|
| `present` | 344 × 520 | arms open, lab coat | covers, openers, "here it is" |
| `wave` | 244 × 520 | waving, broad smile | sign-offs, closes |
| `tablet` | 233 × 520 | reading a device | product and demo beats |
| `ai` | 288 × 520 | holding an AI hologram, black hoodie | dark boards, AI beats |
| `point-right` | 304 × 520 | pointing | "look at this", transitions |
| `idea` | 237 × 520 | finger up, mid-sentence | tips, a caveat, one more thing |

`rig.json` carries, per pose: file path, pixel size, figure bounding box, and
for each eye `cx, cy, rx, ry` (post-scale) plus `lid`, the sampled colour a
closed eyelid should be.

---

## 4. The motion

Four seconds, looping, driven entirely by `t`.

```
breathe   lift  = -2.4 · sin(2πp)              px
tilt      angle =  0.9 · sin(2πp + 0.9)        deg
swell     scale =  1 + 0.006 · sin(2πp)
blink     two per loop, at p = 0.30 and p = 0.76
          close 55 ms · hold 30 ms · open 75 ms
```

The head tilt lags the breath by about a fifth of a cycle. That lag is what
makes it read as a body rather than a sticker being nudged up and down.

### How the blink works

The eyelid is a **panel that slides down inside a clip of the eye opening.**
Clip first, then move — that way the lid can never spill onto the brow, the
nose bridge or the hair, however far it travels. A lash line rides on the
panel, positioned so that at full travel it lands just below the eye's centre,
where a shut eye's lashes actually sit.

**The lid never closes all the way.** It stops at `SHUT = 0.82`. A fully shut
eye on a flat cut-out reads as a pale disc stuck to the face, because the lid
is one flat colour while the socket around it is shaded. Leaving a sliver
costs nothing at 30 fps and removes the artefact entirely.

The lid colour is sampled from the cheek just under the eye, then taken down
6%. Sampling *above* the eye does not work on this character: the brow is
almost black.

---

## 5. Files

```
mascot/
  cuteify.py            the eye edit + rig.json writer
  rig.html              the rig itself; pure function of t
  render_loop.js        frame renderer
  rig.json              per-pose geometry, eye boxes, lid colours
  src/*.webp            the untouched source cut-outs
  cute/*.webp           the big-eyed versions — use these
  out/
    frames-present/     120 PNGs with alpha
    mascot-idle-present.webm   alpha loop, VP9
    mascot-idle-present.mp4    flattened on brand paper
    mascot-idle-present-sheet.png  12-frame sprite sheet
```

## 6. Using it

**In a web page or an artifact.** Copy `rig.html`, `rig.json` and `cute/`.
Open `rig.html?pose=wave&bg=paper&play=1`. For a fixed frame, call
`window.__rig.apply(t)`.

**In a video.** Mount the still and build the lid SVG from `rig.json`, then
drive it off the film's own clock. `video/film.js` does exactly this in
`mountMascot()` and `liveMascot()` — about 30 lines, copy them.

**As a loop over other footage.** `mascot-idle-present.webm` carries real
alpha. Overlay it:

```bash
ffmpeg -i bg.mp4 -i mascot-idle-present.webm \
  -filter_complex "[1:v]scale=420:-1[m];[0:v][m]overlay=W-w-80:H-h-60:shortest=1" out.mp4
```

**As a still.** Use `cute/*.webp` directly. Never recolour him, never ghost
him back behind text, and never let him cover a word.

**Rendering a fresh loop:**

```bash
node render_loop.js wave 30 4 2        # pose, fps, loop seconds, pixel ratio
ffmpeg -framerate 30 -i out/frames-wave/%04d.png \
  -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 out/mascot-idle-wave.webm
```

## 7. Identity lock

Carried over from the studio playbook, unchanged:

> Chibi 3D collectible style. Voluminous curly dark hair, thin moustache and
> goatee. White lab coat with a blue cross badge, navy polo, navy cargo
> trousers, white and blue sneakers, black smartwatch.
> Editions: black hoodie with headphones, laptop or AI hologram; navy suit.

Brand: blue `#3F6DFF` (deep `#2346C9`, light `#7EA2FF`) on near-black or
off-white `#F1F1EF`.

## 8. Known limits

- **Eyes only.** There is no mouth rig and no gaze. Lip-sync needs a chest-up
  base plus mouth-only edits of that same base, which is still the open item
  in the playbook.
- **One angle per pose.** The rig cannot turn his head; it tilts.
- **The fully-closed frame is the weakest.** Hence the 0.82 cap. If you ever
  need a hard close — a wink, a long blink — paint that frame by hand.
- **The eye edit is resampled, not redrawn.** At display sizes above roughly
  900 px tall the feather edge starts to be visible on a still. Up to about
  600 px, which covers every use so far, it is invisible.
