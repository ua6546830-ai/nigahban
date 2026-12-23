# Deploying Nigahban

The repository is the source of truth. Once Vercel is connected to it, every
`git push` to `main` redeploys automatically — that is the "change it here and
it changes there" part, and it needs setting up exactly once.

**Repository:** https://github.com/ua6546830-ai/nigahban

## One-time setup (about two minutes, and only you can do it)

1. Go to https://vercel.com/new
2. **Import Git Repository** → pick `ua6546830-ai/nigahban`.
   If the repo is not listed, click *Adjust GitHub App Permissions* and grant
   Vercel access to it.
3. Leave every build setting alone. `vercel.json` in the repo root already
   says what to do:
   - Framework Preset: **Other** (`"framework": null`)
   - Build Command: **empty** — nothing is compiled
   - Output Directory: **`app`**
   - Install Command: **empty**
4. Click **Deploy**.

That's it. There are no environment variables and no secrets; the app is
static and the model runs in the browser.

## What you get

- A production URL on every push to `main`.
- A preview URL on every pull request and every other branch.
- Rollback to any previous deployment from the Vercel dashboard.

## Before you click Deploy, nothing needs checking

Both suites run green in the repo and they are the gate:

```bash
node src/apptest.js       # 26 assertions: screen, plan, hand over, follow up
node src/offlinetest.js   # 10 assertions: it works with the network off
```

## The service worker, and why the first visit is heavy

`app/sw.js` copies the app onto the device — the shell first, then the
runtime, both 17 MB graphs and the demo eyes. So the first visit pulls about
35 MB and every visit after that pulls nothing, which is the whole point: a
pharmacy on a dead connection opens the app and grades an eye.

**Warm it on the venue's wifi** before a demo, then turn the network off and
show it working. The chip in the masthead says *Saved to this device* when
the copy is complete.

You do **not** have to bump anything to deploy. The worker splits the files in
two: the page, its stylesheet and its scripts are fetched fresh whenever there
is a network and from the device when there is not, so a push is live on the
next reload; the graphs, the runtime and the fonts are served from the device
and never re-fetched, because they only change when their bytes change. Both
halves are asserted in `src/offlinetest.js`.

## Why the headers in `vercel.json` matter

The grader runs ONNX Runtime Web with threaded WASM. That needs
`SharedArrayBuffer`, and browsers only hand that out on a cross-origin
isolated page, which is what these two headers do:

```
Cross-Origin-Opener-Policy:   same-origin
Cross-Origin-Embedder-Policy: require-corp
```

If you ever move the app to another host, carry those two headers with it or
inference silently falls back to single-threaded and gets several times
slower. `.wasm` must also be served as `application/wasm`, which the third
header block handles.

## What is deployed, and what is not

`outputDirectory` is `app`, so only `app/` is published: the screening page,
the ONNX runtime, the model and the sample fundus images. The deck, poster,
carousel, manual, marketing films and training code all live in the repo and
are **not** on the public URL. That is deliberate — the deck and the films are
yours to hand out, not to leave sitting on a guessable path.

To publish one of them later, add it to `app/` or give it its own Vercel
project with a different `outputDirectory`.

## Changing something after it is live

```bash
git add -A
git commit -m "what changed"
git push
```

Vercel picks it up within a few seconds. Nothing else to run.

## Rebuilding the assets that are committed as files

The films, boards and deck are rendered, not hand-drawn, so a wrong number is
a one-line edit plus a re-run:

```bash
cd marketing/v3
python3 vo.py reel-a          # only if a script line changed
node shoot.js reel-a          # the frames
python3 mix.py reel-a         # the sound, from the EDL the render wrote
bash encode.sh reel-a         # mux to the final mp4
node shootcards.js            # the ten carousel boards
```

If you change **line one** of a script, the whole chain has to be re-run in
that order and the shot times moved with it: the edit is timed to the voice,
not the other way round. `marketing/v3/README.md` says how.

— Dr Uzair Ahmad, Pharm.D
