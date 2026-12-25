"""Choose the eyes the demo ships with — and say what each one is for.

The samples that were in app/ were the first image of each grade in the test
split, which is no selection rule at all: the model argmaxes four of the five
to "no retinopathy", so anyone who opens the page and presses Sample 4 is
told a severe eye is healthy. That is a worse advertisement than the model
deserves and a worse one than it should get.

The rule here is written down and applied to the held-out split only:

  * for each grade, the TYPICAL correct eye — the one whose probability on
    the true class is nearest the median of the eyes of that grade the model
    gets right. Not the best one. The median one.
  * one eye the model gets WRONG, shipped on purpose and labelled as such,
    because the point of the confidence set is what it does on exactly these.
  * one eye the capture-quality gate REFUSES, so the refusal path is
    reachable from the demo instead of being a paragraph nobody can test.

Nothing is cherry-picked upward: the chooser prints the rank of every eye it
selected so the claim is checkable.

    python3 src/pick_samples.py
"""
import json
import os
import sys

import numpy as np
import onnxruntime as ort
import torch
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
RAW_TEST = os.environ.get("NIGAHBAN_TEST_PARQUET", "/tmp/claude-0/s/453496263570/scratchpad/data/raw/test-00000-of-00001.parquet")
APP = os.path.join(ROOT, "app")
sys.path.insert(0, HERE)
from data import CACHE, eval_tf          # noqa: E402

N_SCAN = int(os.environ.get("SCAN", 3000))


def quality(a):
    """The browser's gate, re-implemented on the 256px cache so the chooser
    and the page agree about which images are ungradable."""
    g = (0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]).astype(np.float32)
    lit = g > 12
    coverage = float(lit.mean())
    brightness = float(g[lit].mean()) if lit.any() else 0.0
    lap = (g[:-2, 1:-1] + g[1:-1, :-2] - 4 * g[1:-1, 1:-1] + g[1:-1, 2:] + g[2:, 1:-1])
    m = lit[1:-1, 1:-1]
    focus = float(lap[m].var()) if m.any() else 0.0
    bad = []
    if coverage < 0.25: bad.append("the retina fills too little of the frame")
    if focus < 12:      bad.append("the image is out of focus")
    if brightness < 28: bad.append("the image is too dark")
    if brightness > 235: bad.append("the image is over-exposed")
    return coverage, brightness, focus, bad


def main():
    x = np.load(f"{CACHE}/test_x.npy", mmap_mode="r")
    y = np.load(f"{CACHE}/test_y.npy")
    n = min(N_SCAN, len(y))
    rng = np.random.default_rng(0)
    idx = np.sort(rng.choice(len(y), n, replace=False))
    print(f"scanning {n} of {len(y)} held-out eyes", flush=True)

    so = ort.SessionOptions()
    so.intra_op_num_threads = 2
    sess = ort.InferenceSession(os.path.join(APP, "dr-model.wasm"), so,
                                providers=["CPUExecutionProvider"])

    P = np.zeros((n, 5), np.float32)
    Q = np.zeros((n, 3), np.float32)
    BAD = [None] * n
    B = 32
    for s in range(0, n, B):
        chunk = idx[s:s + B]
        imgs = [np.ascontiguousarray(x[i]) for i in chunk]
        for k, a in enumerate(imgs):
            c, br, f, bad = quality(a)
            Q[s + k] = (c, br, f); BAD[s + k] = bad
        t = torch.stack([eval_tf(torch.from_numpy(a).permute(2, 0, 1)) for a in imgs]).numpy()
        # the same four views the app reads, so a demo eye behaves on the
        # counter exactly as it behaved when it was picked
        acc = np.zeros((len(chunk), 5), np.float32)
        for v in (t, t[:, :, :, ::-1], t[:, :, ::-1, :], t[:, :, ::-1, ::-1]):
            lg = sess.run(None, {"image": np.ascontiguousarray(v)})[0]
            e = np.exp(lg - lg.max(1, keepdims=True))
            acc += e / e.sum(1, keepdims=True)
        P[s:s + B] = acc / 4
        if s % (B * 20) == 0:
            print(f"  {s}/{n}", flush=True)

    truth = y[idx]
    pred = P.argmax(1)
    gradable = np.array([not b for b in BAD])
    print(f"\nscanned: argmax accuracy {(pred == truth).mean():.3f}, "
          f"within one grade {(np.abs(pred - truth) <= 1).mean():.3f}, "
          f"ungradable by the gate {(~gradable).mean():.1%}")

    picks = []
    for g in range(5):
        ok = np.where((truth == g) & (pred == g) & gradable)[0]
        if not len(ok):
            print(f"grade {g}: the model gets none of these right in the scan — skipped")
            continue
        p_true = P[ok, g]
        order = np.argsort(p_true)                     # least to most confident
        mid = order[len(order) // 2]                   # the median correct eye
        rank = len(order) // 2 + 1
        picks.append({
            "file": f"sample{g}.jpg", "test_index": int(idx[ok[mid]]), "truth": g,
            "role": "typical",
            "note": f"a held-out eye the model grades correctly — the median of the "
                    f"{len(ok)} grade-{g} eyes it gets right in this scan "
                    f"(rank {rank}/{len(ok)} by confidence, so neither its best nor its worst)",
            "probs": [round(float(v), 4) for v in P[ok[mid]]],
        })

    # the miss: a referable eye called healthy, and the least confident such
    # call, because that is the one the confidence set has a chance on
    miss = np.where((truth >= 2) & (pred == 0) & gradable)[0]
    if len(miss):
        j = miss[np.argmin(P[miss, 0])]
        picks.append({
            "file": "sample-miss.jpg", "test_index": int(idx[j]), "truth": int(truth[j]),
            "role": "miss",
            "note": f"the model gets this one WRONG: a held-out grade-{int(truth[j])} eye it calls "
                    f"grade 0. Shipped on purpose. Watch what the confidence set does, and read "
                    f"the disclaimer again.",
            "probs": [round(float(v), 4) for v in P[j]],
        })

    # the refusal: an eye the capture gate will not grade at all
    ug = np.where(~gradable)[0]
    if len(ug):
        j = ug[np.argmin(Q[ug, 2])]                     # the blurriest
        picks.append({
            "file": "sample-ungradable.jpg", "test_index": int(idx[j]), "truth": int(truth[j]),
            "role": "ungradable",
            "note": "the capture-quality gate refuses this photograph rather than guessing at it: "
                    + "; ".join(BAD[j]),
            "quality": {"coverage": round(float(Q[j, 0]), 3),
                        "brightness": round(float(Q[j, 1]), 1),
                        "focus": round(float(Q[j, 2]), 1)},
        })

    # The original photograph, not the 256-pixel cache: shrinking and re-saving
    # it moved the probabilities enough to change what the demo shows.
    raw, i = {p["test_index"]: None for p in picks}, 0
    for b in pq.ParquetFile(RAW_TEST).iter_batches(batch_size=200, columns=["image"]):
        for r in b.column(0).field("bytes"):
            if i in raw: raw[i] = r.as_py()
            i += 1
    for p in picks:
        with open(os.path.join(APP, p["file"]), "wb") as f: f.write(raw[p["test_index"]])
        print(f"  wrote app/{p['file']}  (test #{p['test_index']}, truth {p['truth']}, {p['role']})")

    json.dump({"source": "EyePACS held-out test split, never seen in training or calibration",
               "scan_size": n, "samples": picks},
              open(os.path.join(APP, "samples.json"), "w"), indent=2)
    print("  wrote app/samples.json")


if __name__ == "__main__":
    main()
