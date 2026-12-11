"""Does test-time augmentation earn its cost?

The honest options for a better model, on four CPU cores with no GPU, are
short. Both backbones converged by epoch 7; another run of the same recipe
buys nothing. Test-time augmentation is the one lever left that costs no
training at all: run the same graph over flipped copies of the eye and
average. A fundus photograph has no canonical orientation — the training
transform already flips and rotates freely — so the flips are legitimate
views of the same eye rather than a trick.

It is not free: each extra view is another forward pass in the browser, and
"half a second" is part of what this thing promises. So this script measures
it and prints the price, per policy, and the decision is made on the numbers.

    python3 src/tta.py            # writes reports/tta.json

Nothing downstream changes unless the numbers say so.
"""
import os, sys, json, time, numpy as np, torch, timm
import torch.nn.functional as F
from torch.utils.data import DataLoader

sys.path.insert(0, os.path.dirname(__file__))
from data import RetinaDS
from train_odir import OdirDS, CLASSES, macro_auc
from metrics import full_report
import conformal as C

torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "models")
REPORTS = os.path.join(HERE, "..", "reports")
ALPHA = 0.10

# The views, in the order a browser would add them: cheapest first.
VIEWS = {
    "plain":  lambda x: x,
    "hflip":  lambda x: torch.flip(x, [3]),
    "vflip":  lambda x: torch.flip(x, [2]),
    "hvflip": lambda x: torch.flip(x, [2, 3]),
}
POLICIES = {"1 view": ["plain"],
            "2 views": ["plain", "hflip"],
            "4 views": ["plain", "hflip", "vflip", "hvflip"]}


@torch.no_grad()
def view_probs(model, ds, tag):
    """Softmax probabilities per view, [V, N, K], plus seconds per view."""
    model.eval()
    acc = {k: [] for k in VIEWS}
    Y, t0 = [], time.time()
    for i, (x, y) in enumerate(DataLoader(ds, batch_size=48, num_workers=2)):
        Y.append(y.numpy())
        for k, f in VIEWS.items():
            acc[k].append(F.softmax(model(f(x)), 1).numpy())
        if i % 20 == 0:
            print(f"  {tag} batch {i}", flush=True)
    secs = (time.time() - t0) / len(VIEWS)
    return {k: np.concatenate(v) for k, v in acc.items()}, np.concatenate(Y), secs


def load(name, n):
    ck = torch.load(f"{OUT}/{name}", map_location="cpu", weights_only=False)
    m = timm.create_model("mobilenetv3_large_100", pretrained=False, num_classes=n)
    m.load_state_dict(ck["state_dict"]); m.eval()
    return m, ck


def mix(v, keys):
    return np.mean([v[k] for k in keys], axis=0)


report = {"alpha": ALPHA, "note": "views are flips only; a fundus has no canonical orientation"}

# ---------------- diabetic retinopathy ----------------
m, ck = load("best.pt", 5)
print("DR: val", flush=True)
vv, yv, _ = view_probs(m, RetinaDS("val"), "val")
print("DR: test", flush=True)
vt, yt, secs = view_probs(m, RetinaDS("test"), "test")

dr = {}
for name, keys in POLICIES.items():
    pv, pt = mix(vv, keys), mix(vt, keys)
    q = C.calibrate(pv, yv, ALPHA)
    r = full_report(yt, pt, ck["thresholds"])
    cf = C.evaluate(pt, yt, q)
    dr[name] = {
        "qwk": r["qwk"], "accuracy": r["accuracy"],
        "referable_auc": r["referable"]["auc"],
        "sight_threatening_auc": r["sight_threatening"]["auc"],
        "qhat": cf["qhat"], "coverage": cf["empirical_coverage"],
        "mean_set_size": cf["mean_set_size"],
        "auto_cleared": cf["auto_cleared_fraction"],
        "accuracy_on_auto_cleared": cf["accuracy_on_auto_cleared"],
        "forward_passes": len(keys),
        "seconds_per_eye_cpu": round(secs * len(keys) / len(yt), 4),
    }
    print(f"DR {name:8s} qwk {r['qwk']:.4f} | ref AUC {r['referable']['auc']:.4f} "
          f"| sight AUC {r['sight_threatening']['auc']:.4f} | cover {cf['empirical_coverage']:.3f} "
          f"| cleared {cf['auto_cleared_fraction']:.3f} @ {cf['accuracy_on_auto_cleared']:.3f}", flush=True)
report["diabetic_retinopathy"] = dr

# ---------------- ocular disease ----------------
m2, ck2 = load("odir_best.pt", 8)
print("ODIR: val", flush=True)
ov, oyv, _ = view_probs(m2, OdirDS("val"), "val")
print("ODIR: test", flush=True)
ot, oyt, osecs = view_probs(m2, OdirDS("test"), "test")

oc = {}
for name, keys in POLICIES.items():
    pv, pt = mix(ov, keys), mix(ot, keys)
    q = C.calibrate(pv, oyv, ALPHA)
    mauc, per = macro_auc(oyt, pt)
    cf = C.evaluate(pt, oyt, q)
    oc[name] = {
        "macro_auc": mauc, "per_class_auc": per,
        "accuracy": float((pt.argmax(1) == oyt).mean()),
        "qhat": cf["qhat"], "coverage": cf["empirical_coverage"],
        "auto_cleared": cf["auto_cleared_fraction"],
        "accuracy_on_auto_cleared": cf["accuracy_on_auto_cleared"],
        "forward_passes": len(keys),
        "seconds_per_eye_cpu": round(osecs * len(keys) / len(oyt), 4),
    }
    print(f"ODIR {name:8s} macro AUC {mauc:.4f} | cover {cf['coverage'] if 'coverage' in cf else cf['empirical_coverage']:.3f} "
          f"| cleared {cf['auto_cleared_fraction']:.3f}", flush=True)
report["ocular_disease"] = oc

json.dump(report, open(f"{REPORTS}/tta.json", "w"), indent=2)
print("wrote reports/tta.json", flush=True)
