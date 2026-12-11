"""Fine-tune MobileNetV3 on EyePACS for 5-class diabetic retinopathy grading.

Chosen for deployability: 4.2M params exports to a ~9 MB quantised ONNX file
that runs offline, in-browser, on a mid-range Android phone.
"""
import json, os, sys, time, numpy as np, torch, timm
import torch.nn.functional as F
from torch.utils.data import DataLoader, WeightedRandomSampler

sys.path.insert(0, os.path.dirname(__file__))
from data import RetinaDS
from metrics import expected_grade, fit_thresholds, full_report, qwk, apply_thresholds

torch.set_num_threads(4)
torch.manual_seed(0); np.random.seed(0)

EPOCHS = int(os.environ.get("EPOCHS", 12))
BS = 24
OUT = os.path.join(os.path.dirname(__file__), "..", "models")
REPORTS = os.path.join(os.path.dirname(__file__), "..", "reports")
os.makedirs(OUT, exist_ok=True); os.makedirs(REPORTS, exist_ok=True)


def make_loaders():
    tr = RetinaDS("train", train=True)
    va = RetinaDS("val")
    # Soft class rebalancing: w ~ 1/sqrt(freq) keeps enough grade-0 to stay calibrated
    counts = np.bincount(tr.y, minlength=5).astype(np.float64)
    w_class = 1.0 / np.sqrt(counts)
    w_class = w_class / w_class.sum() * 5
    weights = w_class[tr.y]
    sampler = WeightedRandomSampler(torch.as_tensor(weights), num_samples=len(tr), replacement=True)
    dl_tr = DataLoader(tr, batch_size=BS, sampler=sampler, num_workers=2,
                       drop_last=True, persistent_workers=True, prefetch_factor=4)
    dl_va = DataLoader(va, batch_size=48, shuffle=False, num_workers=2, persistent_workers=True)
    print(f"train {len(tr)} | val {len(va)} | class counts {counts.tolist()}", flush=True)
    return dl_tr, dl_va


@torch.no_grad()
def predict(model, loader):
    model.eval()
    P, Y = [], []
    for x, y in loader:
        P.append(F.softmax(model(x), dim=1).numpy()); Y.append(y.numpy())
    return np.concatenate(P), np.concatenate(Y)


def main():
    dl_tr, dl_va = make_loaders()
    model = timm.create_model("mobilenetv3_large_100", pretrained=True, num_classes=5,
                              drop_rate=0.3)
    ema = timm.utils.ModelEmaV2(model, decay=0.995)
    opt = torch.optim.AdamW(model.parameters(), lr=1.2e-3, weight_decay=1e-4)
    steps = len(dl_tr) * EPOCHS
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=1.2e-3, total_steps=steps,
                                                pct_start=0.25)
    # Ordinal-aware label smoothing: neighbouring grades are not equally wrong
    dist = torch.abs(torch.arange(5).view(1, 5) - torch.arange(5).view(5, 1)).float()
    soft = torch.softmax(-dist * 2.2, dim=1)

    history, best = [], -1.0
    for ep in range(EPOCHS):
        model.train(); t0 = time.time(); tot = 0.0; seen = 0
        for i, (x, y) in enumerate(dl_tr):
            opt.zero_grad()
            loss = torch.sum(-soft[y] * F.log_softmax(model(x), dim=1), dim=1).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step(); sched.step(); ema.update(model)
            tot += loss.item() * len(y); seen += len(y)
            if i % 100 == 0:
                print(f"  ep{ep} step {i}/{len(dl_tr)} loss {tot/seen:.4f} "
                      f"lr {sched.get_last_lr()[0]:.2e} {time.time()-t0:.0f}s", flush=True)

        probs, yv = predict(ema.module, dl_va)
        ev = expected_grade(probs)
        th = fit_thresholds(ev, yv)
        k = qwk(yv, apply_thresholds(ev, th))
        rec = {"epoch": ep, "train_loss": tot / seen, "val_qwk": k,
               "minutes": round((time.time() - t0) / 60, 1)}
        history.append(rec); print("EPOCH", json.dumps(rec), flush=True)
        if k > best:
            best = k
            torch.save({"state_dict": ema.module.state_dict(), "thresholds": th,
                        "val_qwk": k, "epoch": ep}, f"{OUT}/best.pt")
            print(f"  ** saved best (qwk {k:.4f})", flush=True)
        json.dump(history, open(f"{REPORTS}/history.json", "w"), indent=2)

    print(f"BEST val QWK {best:.4f}", flush=True)


if __name__ == "__main__":
    main()
