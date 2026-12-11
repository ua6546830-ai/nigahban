"""Conformal calibration for both models + the combined report the deck quotes."""
import os, sys, json, numpy as np, torch, timm
import torch.nn.functional as F
from torch.utils.data import DataLoader

sys.path.insert(0, os.path.dirname(__file__))
from data import RetinaDS
from train_odir import OdirDS, CLASSES, macro_auc
from metrics import full_report
import conformal as C
from sklearn.metrics import f1_score

torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT, REPORTS = os.path.join(HERE, "..", "models"), os.path.join(HERE, "..", "reports")
ALPHA = 0.10


@torch.no_grad()
def probs(model, ds):
    model.eval(); P, Y = [], []
    for x, y in DataLoader(ds, batch_size=48, num_workers=2):
        P.append(F.softmax(model(x), 1).numpy()); Y.append(y.numpy())
    return np.concatenate(P), np.concatenate(Y)


def load(name, n):
    ck = torch.load(f"{OUT}/{name}", map_location="cpu", weights_only=False)
    m = timm.create_model("mobilenetv3_large_100", pretrained=False, num_classes=n)
    m.load_state_dict(ck["state_dict"]); m.eval()
    return m, ck


out = {"alpha": ALPHA, "coverage_target": 1 - ALPHA}

# ---- diabetic retinopathy severity ----
m, ck = load("best.pt", 5)
pv, yv = probs(m, RetinaDS("val"))
pt, yt = probs(m, RetinaDS("test"))
q = C.calibrate(pv, yv, ALPHA)
dr = full_report(yt, pt, ck["thresholds"])
dr["conformal"] = C.evaluate(pt, yt, q)
dr["workload_per_1000"] = C.workload(dr["conformal"])
dr["backbone"] = "mobilenetv3_large_100"
out["diabetic_retinopathy"] = dr
print("DR qwk", round(dr["qwk"], 4),
      "| referable AUC", round(dr["referable"]["auc"], 4),
      "| coverage", round(dr["conformal"]["empirical_coverage"], 3),
      "| auto-cleared", round(dr["conformal"]["auto_cleared_fraction"], 3), flush=True)

# ---- ocular disease screen ----
if os.path.exists(f"{OUT}/odir_best.pt"):
    m2, ck2 = load("odir_best.pt", 8)
    pv2, yv2 = probs(m2, OdirDS("val"))
    pt2, yt2 = probs(m2, OdirDS("test"))
    q2 = C.calibrate(pv2, yv2, ALPHA)
    mauc, per = macro_auc(yt2, pt2)
    oc = {
        "classes": CLASSES,
        "macro_auc": mauc,
        "per_class_auc": per,
        "macro_f1": float(f1_score(yt2, pt2.argmax(1), average="macro")),
        "accuracy": float((pt2.argmax(1) == yt2).mean()),
        "test_distribution": np.bincount(yt2, minlength=8).tolist(),
        "n": int(len(yt2)),
        "split": "patient-level (no eye of a patient spans splits)",
    }
    oc["conformal"] = C.evaluate(pt2, yt2, q2)
    oc["workload_per_1000"] = C.workload(oc["conformal"])
    out["ocular_disease"] = oc
    print("ODIR macro AUC", round(mauc, 4), "| coverage",
          round(oc["conformal"]["empirical_coverage"], 3), flush=True)

for k in ("nigahban.onnx", "nigahban-ocular.onnx"):
    p = f"{OUT}/{k}"
    if os.path.exists(p):
        out.setdefault("artifacts", {})[k] = round(os.path.getsize(p) / 1e6, 2)

json.dump(out, open(f"{REPORTS}/evaluation.json", "w"), indent=2)
print("wrote reports/evaluation.json", flush=True)
