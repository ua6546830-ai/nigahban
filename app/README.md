# app/ — the deployed site

This folder is the whole product and it is static. There is no build step and no
server: `index.html`, one stylesheet, one script, the two ONNX graphs and the
ONNX Runtime WebAssembly files.

`dr-model.wasm` and `ocular-model.wasm` are **ONNX graphs**, not WebAssembly
modules. They carry the `.wasm` extension because the host they were first
published to serves only a fixed set of extensions, and `app.js` loads them as
raw bytes (`new Uint8Array(await res.arrayBuffer())`), so neither the extension
nor the MIME type matters to ONNX Runtime. They are byte-identical to
`models/nigahban.onnx` and `models/ocular.onnx` produced by `src/export_onnx.py`
and `src/export_odir.py`.

Serve it with anything:

```bash
python -m http.server 8077
```

## What is in here

| | |
|---|---|
| `index.html` | the whole interface: three stages, one page |
| `app.css` | the design system — one `:root` light set and one `.dark` set, shadcn-standard token names in the brand's blue |
| `app.js` | capture, preprocessing, both models, the heat map, the registry |
| `offline.js` | the half that needs no model: the protocol planner, the on-device registry, the browser's own voice |
| `sw.js` | the service worker that copies the app and both graphs onto the device |
| `fonts/` | Poppins, Inter, JetBrains Mono, Noto Nastaliq Urdu — self-hosted |
| `dr-model.wasm`, `ocular-model.wasm` | the two ONNX graphs |
| `evaluation.json`, `samples.json`, `*_meta.json` | written by `src/ship.py`, read by the accuracy panel |

## Offline is meant literally

The page fetches nothing from any other origin — no font CDN, no analytics, no
model host. On the first visit the service worker copies the shell, then the
runtime, both 17 MB graphs and the demo eyes into the browser's cache, and the
chip in the masthead says so: *Saved to this device — opens with no network*.

The split matters: the page and its scripts are fetched fresh whenever there
is a network, so a deploy is never hidden behind the cache, while the two
graphs, the runtime and the fonts are served from the device and never
re-fetched. That claim is a test, not a sentence:

```bash
node src/offlinetest.js
```

It loads the page, waits for the copy to finish, turns the network off **at the
browser** so the server cannot answer by accident, reloads, and screens an eye.

## The three screens

The tool has three stages — screen, plan, follow up — and a fourth screen that is not
part of the tool at all. **Hand the phone over** replaces the whole interface with the
patient's own screen: the same plain-words reading at 31 px, in their language, with
the tool put inert behind it so nothing can be reached by prodding, and one button back
that a patient would not press by accident. The pharmacist's panel is for a
professional reading a confidence set; this is for somebody holding a phone at arm's
length with an eye problem, once.

## Design tokens

`app.css` opens with a `:root` / `.dark` pair using the shadcn names
(`--background`, `--primary`, `--muted`, `--chart-1` …) as HSL channel triples.
Everything else in the file is written against those, so the palette is one
place. The brand's blue is `#3f6dff` → `hsl(226 100% 62%)`; the paper is
`#f1f1ef`; the ink is `#0b0d14`.
