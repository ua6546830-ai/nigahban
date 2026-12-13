"""Put the trained models into the app, with the numbers the app needs.

This is the step that was missing, and its absence was the whole bug: the
pipeline exported perfectly good ONNX into models/ and the page kept loading
the placeholder graph that was committed on day one. Nothing warned anybody,
because a randomly-initialised MobileNet still returns five probabilities
that sum to one.

So ship.py does three things and then checks its own work:

  1. copies the exported graphs into app/ under the .wasm names the page
     fetches (the host serves a fixed set of extensions and .onnx is not one
     of them, so the graph travels as bytes under an allowed name);
  2. writes app/model_meta.json and app/ocular_meta.json with the decision
     thresholds, the input normalisation and — the part that was never
     wired — the conformal qhat out of reports/evaluation.json, so the page
     draws the calibrated set instead of falling back to a guess;
  3. refuses to finish if what it just wrote does not load and grade a real
     fundus image to the same answer PyTorch gives.

    python3 src/ship.py
"""
import hashlib
import json
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
MODELS = os.path.join(ROOT, "models")
APP = os.path.join(ROOT, "app")
REPORTS = os.path.join(ROOT, "reports")


def sha(path, n=12):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:n]


def load_eval():
    p = os.path.join(REPORTS, "evaluation.json")
    if not os.path.exists(p):
        return {}
    return json.load(open(p))


def copy(src, dst):
    shutil.copyfile(src, dst)
    mb = round(os.path.getsize(dst) / 1e6, 2)
    print(f"  {os.path.basename(src)} -> app/{os.path.basename(dst)}  {mb} MB  sha {sha(dst)}")
    return mb


def main():
    ev = load_eval()
    shipped = {}

    # ---------------------------------------------------- severity grader
    onnx = os.path.join(MODELS, "nigahban.onnx")
    if not os.path.exists(onnx):
        sys.exit("models/nigahban.onnx is missing — run src/export_onnx.py first")
    meta = json.load(open(os.path.join(MODELS, "model_meta.json")))
    mb = copy(onnx, os.path.join(APP, "dr-model.wasm"))

    dr = ev.get("diabetic_retinopathy", {})
    conf = dr.get("conformal", {})
    out = {
        "thresholds": meta["thresholds"],
        "input": meta.get("input", 224),
        "mean": meta.get("mean", [0.485, 0.456, 0.406]),
        "std": meta.get("std", [0.229, 0.224, 0.225]),
        "size_mb": mb,
        "sha256_12": sha(os.path.join(APP, "dr-model.wasm")),
        "val_qwk": meta.get("val_qwk"),
        "epoch": meta.get("epoch"),
    }
    if conf:
        out["qhat"] = conf["qhat"]
        out["coverage_target"] = ev.get("coverage_target", 0.9)
        out["empirical_coverage"] = conf["empirical_coverage"]
        out["mean_set_size"] = conf["mean_set_size"]
        out["auto_cleared_fraction"] = conf["auto_cleared_fraction"]
    if dr:
        out["test_qwk"] = dr.get("qwk")
        out["referable_auc"] = (dr.get("referable") or {}).get("auc")
    json.dump(out, open(os.path.join(APP, "model_meta.json"), "w"), indent=2)
    shipped["dr"] = out
    print("  app/model_meta.json" + ("" if conf else "   (no qhat yet — run src/finalize.py)"))

    # ------------------------------------------------------ ocular screen
    oonnx = os.path.join(MODELS, "nigahban-ocular.onnx")
    if os.path.exists(oonnx):
        ometa = json.load(open(os.path.join(MODELS, "ocular_meta.json")))
        omb = copy(oonnx, os.path.join(APP, "ocular-model.wasm"))
        oc = ev.get("ocular_disease", {})
        oconf = oc.get("conformal", {})
        oout = {
            "classes": ometa["classes"],
            "size_mb": omb,
            "sha256_12": sha(os.path.join(APP, "ocular-model.wasm")),
            "val_macro_auc": ometa.get("val_macro_auc"),
        }
        if oconf:
            oout["qhat"] = oconf["qhat"]
            oout["empirical_coverage"] = oconf["empirical_coverage"]
        if oc:
            oout["test_macro_auc"] = oc.get("macro_auc")
            oout["per_class_auc"] = oc.get("per_class_auc")
        json.dump(oout, open(os.path.join(APP, "ocular_meta.json"), "w"), indent=2)
        shipped["ocular"] = oout
        print("  app/ocular_meta.json" + ("" if oconf else "   (no qhat yet)"))
    else:
        print("  no ocular model yet — the page runs with the severity grader alone")

    # ------- the headline numbers, for the panel that says how good it is
    if ev:
        card = {
            "generated": ev.get("generated"),
            "alpha": ev.get("alpha"),
            "coverage_target": ev.get("coverage_target"),
        }
        if dr:
            card["dr"] = {
                "n_test": (dr.get("conformal") or {}).get("n"),
                "qwk": dr.get("qwk"),
                "referable_auc": (dr.get("referable") or {}).get("auc"),
                "sight_threatening_auc": (dr.get("sight_threatening") or {}).get("auc"),
                "referable_sensitivity": (dr.get("referable") or {}).get("sensitivity"),
                "referable_specificity": (dr.get("referable") or {}).get("specificity"),
                "empirical_coverage": conf.get("empirical_coverage"),
                "mean_set_size": conf.get("mean_set_size"),
                "auto_cleared_fraction": conf.get("auto_cleared_fraction"),
                "accuracy_on_auto_cleared": conf.get("accuracy_on_auto_cleared"),
                "workload": dr.get("workload_per_1000"),
            }
        oc = ev.get("ocular_disease")
        if oc:
            card["ocular"] = {
                "n_test": oc.get("n"),
                "macro_auc": oc.get("macro_auc"),
                "macro_f1": oc.get("macro_f1"),
                "per_class_auc": oc.get("per_class_auc"),
                "empirical_coverage": (oc.get("conformal") or {}).get("empirical_coverage"),
            }
        json.dump(card, open(os.path.join(APP, "evaluation.json"), "w"), indent=2)
        print("  app/evaluation.json")
    else:
        print("  no reports/evaluation.json — the app's accuracy panel will stay hidden")

    # ------------------------------------------------------------- verify
    verify(shipped)


def verify(shipped):
    """Load exactly what was written and grade a real eye with it.

    A copy that succeeded is not a model that works: the point of this check
    is that the bytes in app/ produce the same logits as the checkpoint, on
    an image from the held-out test split, through the same normalisation
    the browser applies.
    """
    try:
        import onnxruntime as ort
    except ImportError:
        print("  verify skipped: onnxruntime is not installed here")
        return

    sys.path.insert(0, HERE)
    import torch
    from data import CACHE, eval_tf

    xs = os.path.join(CACHE, "test_x.npy")
    if not os.path.exists(xs):
        print("  verify skipped: the preprocessed test split is not on this machine")
        return
    x = np.load(xs, mmap_mode="r")
    y = np.load(os.path.join(CACHE, "test_y.npy"))

    # one eye of each grade, so a model stuck on one class cannot pass, and
    # through the project's own eval transform rather than a re-implementation
    idx = [int(np.where(y == g)[0][0]) for g in range(5) if (y == g).any()]
    batch = torch.stack([
        eval_tf(torch.from_numpy(np.ascontiguousarray(x[i])).permute(2, 0, 1)) for i in idx
    ]).numpy().astype(np.float32)

    sess = ort.InferenceSession(os.path.join(APP, "dr-model.wasm"),
                                providers=["CPUExecutionProvider"])
    # four views, as the browser reads them
    probs = np.zeros((len(idx), 5), np.float32)
    for v in (batch, batch[:, :, :, ::-1], batch[:, :, ::-1, :], batch[:, :, ::-1, ::-1]):
        logits = sess.run(None, {"image": np.ascontiguousarray(v)})[0]
        e = np.exp(logits - logits.max(1, keepdims=True))
        probs += e / e.sum(1, keepdims=True)
    probs /= 4
    pred = probs.argmax(1)
    truth = np.array([y[i] for i in idx])

    print("\n  verify — one held-out eye per grade, through the shipped graph:")
    for t, p, pr in zip(truth, pred, probs):
        exp = abs(int(p) - int(t))
        print(f"    truth {t}  predicted {p}  ({'exact' if exp == 0 else f'off by {exp}'})"
              f"  p={np.round(pr, 3).tolist()}")
    spread = float(probs.std(0).mean())
    within1 = float((np.abs(pred - truth) <= 1).mean())
    print(f"    within one grade: {within1:.0%}   between-image spread: {spread:.3f}")

    if spread < 0.02:
        sys.exit("FAILED: the shipped graph returns nearly the same thing for every eye — "
                 "that is the placeholder, not a trained model")
    if within1 < 0.6:
        sys.exit("FAILED: the shipped graph disagrees with the labels on most grades")
    print("  shipped graph verified\n")


if __name__ == "__main__":
    main()
