"""Held-out test-set evaluation + image-quality statistics used for the gradability gate."""
import os, sys, json, numpy as np, torch, timm
import torch.nn.functional as F
from torch.utils.data import DataLoader

sys.path.insert(0, os.path.dirname(__file__))
from data import RetinaDS, CACHE
from metrics import full_report, expected_grade, apply_thresholds, qwk

torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT, REPORTS = os.path.join(HERE, "..", "models"), os.path.join(HERE, "..", "reports")


@torch.no_grad()
def torch_probs(model, split):
    dl = DataLoader(RetinaDS(split), batch_size=48, num_workers=2)
    P, Y = [], []
    for x, y in dl:
        P.append(F.softmax(model(x), 1).numpy()); Y.append(y.numpy())
    return np.concatenate(P), np.concatenate(Y)


def onnx_probs(path, split, limit=1500):
    import onnxruntime as ort
    ds = RetinaDS(split)
    sess = ort.InferenceSession(path, providers=["CPUExecutionProvider"])
    idx = np.linspace(0, len(ds) - 1, min(limit, len(ds))).astype(int)
    P, Y = [], []
    for i in range(0, len(idx), 32):
        batch = [ds[int(j)] for j in idx[i:i + 32]]
        x = torch.stack([b[0] for b in batch]).numpy()
        lg = sess.run(["logits"], {"image": x})[0]
        e = np.exp(lg - lg.max(1, keepdims=True))
        P.append(e / e.sum(1, keepdims=True)); Y.append([b[1] for b in batch])
    return np.concatenate(P), np.concatenate(Y)


def quality_stats():
    """Focus (Laplacian variance), brightness and retina coverage on real test images.

    These distributions set the thresholds for the browser's 'retake' gate, so the
    gate is calibrated on data rather than guessed.
    """
    x = np.load(f"{CACHE}/test_x.npy", mmap_mode="r")
    idx = np.linspace(0, len(x) - 1, 1200).astype(int)
    k = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float32)
    foc, bri, cov = [], [], []
    for i in idx:
        img = np.asarray(x[i], dtype=np.float32)
        g = img @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        m = g > 12
        cov.append(float(m.mean()))
        if m.sum() < 100:
            foc.append(0.0); bri.append(0.0); continue
        lap = (k[0, 1] * g[:-2, 1:-1] + k[1, 0] * g[1:-1, :-2] + k[1, 1] * g[1:-1, 1:-1]
               + k[1, 2] * g[1:-1, 2:] + k[2, 1] * g[2:, 1:-1])
        inner = m[1:-1, 1:-1]
        foc.append(float(lap[inner].var()) if inner.sum() > 100 else 0.0)
        bri.append(float(g[m].mean()))
    q = lambda a, p: float(np.percentile(a, p))
    return {
        "n": len(idx),
        "focus_laplacian_var": {"p1": q(foc, 1), "p5": q(foc, 5), "p50": q(foc, 50), "p95": q(foc, 95)},
        "mean_brightness_in_retina": {"p1": q(bri, 1), "p5": q(bri, 5), "p50": q(bri, 50), "p95": q(bri, 95)},
        "retina_coverage": {"p1": q(cov, 1), "p5": q(cov, 5), "p50": q(cov, 50), "p95": q(cov, 95)},
    }


def main():
    ck = torch.load(f"{OUT}/best.pt", map_location="cpu", weights_only=False)
    m = timm.create_model("mobilenetv3_large_100", pretrained=False, num_classes=5)
    m.load_state_dict(ck["state_dict"]); m.eval()
    th = ck["thresholds"]

    out = {"val_qwk_at_selection": ck["val_qwk"], "best_epoch": ck["epoch"],
           "thresholds": th, "backbone": "mobilenetv3_large_100", "input_px": 224,
           "train_images": 25290, "dataset": "EyePACS (Kaggle Diabetic Retinopathy Detection)"}

    pt, yt = torch_probs(m, "test")
    out["test"] = full_report(yt, pt, th)
    print("TEST", json.dumps(out["test"], indent=2)[:600], flush=True)

    for name, p in [("fp32", f"{OUT}/nigahban.onnx"), ("int8", f"{OUT}/nigahban.int8.onnx")]:
        if os.path.exists(p):
            po, yo = onnx_probs(p, "test")
            out[f"onnx_{name}"] = {
                "size_mb": round(os.path.getsize(p) / 1e6, 2),
                "qwk_on_subset": qwk(yo, apply_thresholds(expected_grade(po), th)),
                "n": int(len(yo)),
            }
            print(name, out[f"onnx_{name}"], flush=True)

    out["image_quality"] = quality_stats()
    json.dump(out, open(f"{REPORTS}/evaluation.json", "w"), indent=2)
    print("wrote reports/evaluation.json", flush=True)


if __name__ == "__main__":
    main()
