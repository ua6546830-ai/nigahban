"""The counter rule by patient, and results on patients the model never met.

evaluate/workload count eyes. A person has two, and goes home only if both do,
so the share of patients sent home is smaller than the share of eyes. The
public EyePACS split also puts some patients' two eyes on different sides of
the train/test line, so this script repeats the scores on test eyes whose
patient does not appear in training at all.

    python src/patients.py test_probs.npz path/to/parquet_dir
"""
import json
import pathlib
import sys
from collections import defaultdict

import numpy as np
import pyarrow.parquet as pq
from sklearn.metrics import roc_auc_score

import conformal as C


def names(folder, split):
    out = []
    for f in sorted(pathlib.Path(folder).glob(f"{split}-*.parquet")):
        for b in pq.ParquetFile(f).iter_batches(batch_size=200, columns=["image"]):
            out += [r.rsplit("_", 1)[0] for r in b.column(0).field("path").to_pylist()]
    return out


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / 2 / n) / d, z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return [round(float(c - h), 3), round(float(c + h), 3)]


def share(k, n):
    return {"k": int(k), "n": int(n), "share": round(float(k / n), 4), "ci95": wilson(int(k), int(n))}


d = np.load(sys.argv[1])
p, y = d["p"], d["y"]
reports = pathlib.Path(__file__).resolve().parent.parent / "reports"
qhat = json.loads((reports / "evaluation.json").read_text())["diabetic_retinopathy"]["conformal"]["qhat"]
pid = np.array(names(sys.argv[2], "test"))
train = set(names(sys.argv[2], "train"))
assert len(pid) == len(y)

keep, home = C.predict_sets(p, qhat), C.goes_home(p, qhat)
ref, sev = y >= 2, y >= 3
seen = np.array([i in train for i in pid])


def eyes(m):
    return {"eyes": int(m.sum()),
            "referable_auc": round(float(roc_auc_score(ref[m], p[m, 2:].sum(1))), 3),
            "sight_threatening_auc": round(float(roc_auc_score(sev[m], p[m, 3:].sum(1))), 3),
            "coverage": round(float(keep[m][np.arange(m.sum()), y[m]].mean()), 3),
            "referable_sent": share((~home & ref & m).sum(), (ref & m).sum()),
            "sight_threatening_sent": share((~home & sev & m).sum(), (sev & m).sum())}


pair = defaultdict(list)
for i, k in enumerate(pid):
    pair[k].append(i)
two = np.array([v for v in pair.values() if len(v) == 2])
H, R, S = home[two].all(1), ref[two].any(1), sev[two].any(1)
worst = np.array([np.flatnonzero(keep[v].any(0)).max() for v in two])

out = {
    "eyes_all": eyes(np.ones(len(y), bool)),
    "eyes_other_eye_in_training": eyes(seen),
    "eyes_patient_not_in_training": eyes(~seen),
    "patients_both_eyes": {
        "patients": len(two), "referable_prevalence": round(float(R.mean()), 3),
        "home": share(H.sum(), len(two)),
        "photo_read_by_doctor": share((~H & (worst < 2)).sum(), len(two)),
        "referred_in_person": share((worst >= 2).sum(), len(two)),
        "home_missed": share((H & R).sum(), len(two)),
        "referable_sent": share((~H & R).sum(), R.sum()),
        "sight_threatening_sent": share((~H & S).sum(), S.sum())},
}
(reports / "patients.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
