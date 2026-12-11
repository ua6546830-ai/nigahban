"""Ocular-disease screen: 8-class fundus classifier on ODIR-5K.

Deliberately image-only. Age and sex ship with the dataset and the pharmacy
counter knows both, but cataract and AMD correlate so strongly with age that a
context input would let the network shortcut past the retina. Keeping the
sensor clean makes the metrics mean what they say; age belongs in the risk
layer above the model, not inside it.
"""
import json, os, sys, time, numpy as np, torch, timm
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler
from torchvision.transforms import v2
from sklearn.metrics import roc_auc_score, f1_score

sys.path.insert(0, os.path.dirname(__file__))
from data import CACHE, train_tf, eval_tf

torch.set_num_threads(4); torch.manual_seed(0); np.random.seed(0)
EPOCHS = int(os.environ.get("ODIR_EPOCHS", 16))
BS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
OUT, REPORTS = os.path.join(HERE, "..", "models"), os.path.join(HERE, "..", "reports")
CLASSES = ["Normal", "Diabetic retinopathy", "Glaucoma", "Cataract",
           "AMD", "Hypertensive retinopathy", "Pathological myopia", "Other abnormality"]


class OdirDS(Dataset):
    def __init__(self, split, train=False):
        self.x = np.load(f"{CACHE}/odir_{split}_x.npy", mmap_mode="r")
        self.y = np.load(f"{CACHE}/odir_{split}_y.npy")
        self.tf = train_tf if train else eval_tf

    def __len__(self): return len(self.y)

    def __getitem__(self, i):
        img = torch.from_numpy(np.ascontiguousarray(self.x[i])).permute(2, 0, 1)
        return self.tf(img), int(self.y[i])


@torch.no_grad()
def predict(model, loader):
    model.eval(); P, Y = [], []
    for x, y in loader:
        P.append(F.softmax(model(x), 1).numpy()); Y.append(y.numpy())
    return np.concatenate(P), np.concatenate(Y)


def macro_auc(y, p):
    aucs = {}
    for k in range(8):
        yk = (y == k).astype(int)
        aucs[CLASSES[k]] = float(roc_auc_score(yk, p[:, k])) if yk.sum() > 0 else None
    vals = [v for v in aucs.values() if v is not None]
    return float(np.mean(vals)), aucs


def main():
    tr, va = OdirDS("train", True), OdirDS("val")
    counts = np.bincount(tr.y, minlength=8).astype(np.float64)
    w = 1.0 / np.sqrt(counts); w = w / w.sum() * 8
    sampler = WeightedRandomSampler(torch.as_tensor(w[tr.y]), len(tr), replacement=True)
    dl_tr = DataLoader(tr, batch_size=BS, sampler=sampler, num_workers=2,
                       drop_last=True, persistent_workers=True, prefetch_factor=4)
    dl_va = DataLoader(va, batch_size=48, num_workers=2, persistent_workers=True)
    print(f"train {len(tr)} val {len(va)} counts {counts.tolist()}", flush=True)

    model = timm.create_model("mobilenetv3_large_100", pretrained=True, num_classes=8, drop_rate=0.3)
    ema = timm.utils.ModelEmaV2(model, decay=0.995)
    opt = torch.optim.AdamW(model.parameters(), lr=1.2e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=1.2e-3,
                                                total_steps=len(dl_tr) * EPOCHS, pct_start=0.25)
    cw = torch.as_tensor((counts.sum() / (8 * np.maximum(counts, 1))) ** 0.5, dtype=torch.float32)

    hist, best = [], -1.0
    for ep in range(EPOCHS):
        model.train(); t0 = time.time(); tot = seen = 0
        for i, (x, y) in enumerate(dl_tr):
            opt.zero_grad()
            loss = F.cross_entropy(model(x), y, weight=cw, label_smoothing=0.05)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step(); sched.step(); ema.update(model)
            tot += loss.item() * len(y); seen += len(y)
            if i % 60 == 0:
                print(f"  ep{ep} {i}/{len(dl_tr)} loss {tot/seen:.4f} {time.time()-t0:.0f}s", flush=True)
        p, y = predict(ema.module, dl_va)
        mauc, per = macro_auc(y, p)
        f1 = float(f1_score(y, p.argmax(1), average="macro"))
        rec = {"epoch": ep, "loss": tot / seen, "val_macro_auc": mauc, "val_macro_f1": f1,
               "minutes": round((time.time() - t0) / 60, 1)}
        hist.append(rec); print("EPOCH", json.dumps(rec), flush=True)
        if mauc > best:
            best = mauc
            torch.save({"state_dict": ema.module.state_dict(), "val_macro_auc": mauc,
                        "classes": CLASSES, "epoch": ep}, f"{OUT}/odir_best.pt")
            print(f"  ** saved (macro AUC {mauc:.4f})", flush=True)
        json.dump(hist, open(f"{REPORTS}/odir_history.json", "w"), indent=2)
    print(f"BEST val macro AUC {best:.4f}", flush=True)


if __name__ == "__main__":
    main()
