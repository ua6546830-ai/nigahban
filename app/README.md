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
