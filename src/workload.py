"""What the counter rule does to an ophthalmologist's workload.

Rule: an eye goes home only if exactly one grade survives the conformal
cut-off and that grade is 0 or 1. Every other eye goes to an ophthalmologist.

Reads per-eye probabilities (npz with p [n,5] and y [n], averaged over the four
views) for the held-out EyePACS test set, takes the conformal cut-off from
reports/evaluation.json, writes reports/workload.json and refreshes the
workload block inside evaluation.json.

    python src/workload.py test_probs.npz
"""
import json
import pathlib
import sys

import numpy as np

import conformal as C

d = np.load(sys.argv[1])
p, y = d["p"], d["y"]
reports = pathlib.Path(__file__).resolve().parent.parent / "reports"
ev = json.loads((reports / "evaluation.json").read_text())["diabetic_retinopathy"]
qhat = ev["conformal"]["qhat"]
thr = 1 - qhat
keep = C.predict_sets(p, qhat)
only = np.where(keep.sum(1) == 1, keep.argmax(1), -1)
home = C.goes_home(p, qhat)
ref, severe, n = y >= 2, y >= 3, len(y)
per1000 = lambda m: round(1000 * float(m.sum()) / n, 1)

# Benchmark: send the same number of eyes, ranked by P(grade >= 2) alone.
score = p[:, 2:].sum(1)
send = np.zeros(n, bool)
send[np.argsort(-score)[: int((~home).sum())]] = True

out = {
    "n": n, "cutoff": round(thr, 4), "referable_eyes": int(ref.sum()), "severe_eyes": int(severe.sum()),
    "per_1000": {"home": per1000(home), "home_correct": per1000(home & ~ref), "home_missed": per1000(home & ref),
                 "to_specialist": per1000(~home), "single_referable_grade": per1000(only >= 2),
                 "unsure": per1000(~home & (only < 2))},
    "sensitivity_referable": round(float((~home & ref).sum() / ref.sum()), 4),
    "sensitivity_severe": round(float((~home & severe).sum() / severe.sum()), 4),
    "specificity_referable": round(float((home & ~ref).sum() / (~ref).sum()), 4),
    "same_workload_plain_cutoff": {
        "sensitivity_referable": round(float((send & ref).sum() / ref.sum()), 4),
        "sensitivity_severe": round(float((send & severe).sum() / severe.sum()), 4)},
}
dst = reports / "workload.json"
dst.write_text(json.dumps(out, indent=2) + "\n")
full = json.loads((reports / "evaluation.json").read_text())
full["diabetic_retinopathy"]["workload_per_1000"] = C.workload(p, y, qhat)
full["ocular_disease"].pop("workload_per_1000", None)
(reports / "evaluation.json").write_text(json.dumps(full, indent=2))
print(json.dumps(out, indent=2))
