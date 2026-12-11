"""Screening metrics for ordinal DR grading."""
import numpy as np
from sklearn.metrics import cohen_kappa_score, roc_auc_score, confusion_matrix


def qwk(y_true, y_pred) -> float:
    return float(cohen_kappa_score(y_true, y_pred, weights="quadratic"))


def expected_grade(probs: np.ndarray) -> np.ndarray:
    """Ordinal decoding: E[grade] = sum_i i * p_i. Beats argmax on QWK."""
    return probs @ np.arange(probs.shape[1], dtype=np.float64)


def apply_thresholds(ev: np.ndarray, th) -> np.ndarray:
    out = np.zeros(len(ev), dtype=np.int64)
    for t in th:
        out += (ev > t).astype(np.int64)
    return out


def fit_thresholds(ev: np.ndarray, y: np.ndarray) -> list[float]:
    """Coordinate ascent on the 4 cut points that maximise QWK."""
    th = [0.5, 1.5, 2.5, 3.5]
    best = qwk(y, apply_thresholds(ev, th))
    for _ in range(12):
        improved = False
        for i in range(4):
            lo = th[i - 1] + 0.01 if i > 0 else ev.min() - 0.01
            hi = th[i + 1] - 0.01 if i < 3 else ev.max() + 0.01
            if hi <= lo:
                continue
            for cand in np.linspace(lo, hi, 60):
                trial = th.copy(); trial[i] = float(cand)
                s = qwk(y, apply_thresholds(ev, trial))
                if s > best + 1e-6:
                    best, th, improved = s, trial, True
        if not improved:
            break
    return th


def sens_spec(y_true_bin, score, target_spec=None, thresh=None):
    if thresh is None:
        order = np.argsort(-score)
        s_sorted = score[order]; y_sorted = y_true_bin[order]
        neg = (1 - y_sorted).cumsum(); pos = y_sorted.cumsum()
        N, P = (1 - y_true_bin).sum(), y_true_bin.sum()
        spec = 1 - neg / N; sens = pos / P
        ok = np.where(spec >= target_spec)[0]
        k = ok[-1] if len(ok) else 0
        return float(sens[k]), float(spec[k]), float(s_sorted[k])
    pred = score >= thresh
    tp = ((pred == 1) & (y_true_bin == 1)).sum(); fn = ((pred == 0) & (y_true_bin == 1)).sum()
    tn = ((pred == 0) & (y_true_bin == 0)).sum(); fp = ((pred == 1) & (y_true_bin == 0)).sum()
    return float(tp / (tp + fn)), float(tn / (tn + fp)), float(thresh)


def full_report(y: np.ndarray, probs: np.ndarray, th) -> dict:
    ev = expected_grade(probs)
    pred = apply_thresholds(ev, th)
    referable = (y >= 2).astype(int)            # moderate NPDR or worse -> must see ophthalmologist
    sight_threatening = (y >= 3).astype(int)    # severe NPDR / PDR -> urgent
    p_ref = probs[:, 2:].sum(1)
    p_stdr = probs[:, 3:].sum(1)
    sens90, spec90, t90 = sens_spec(referable, p_ref, target_spec=0.90)
    return {
        "qwk": qwk(y, pred),
        "accuracy": float((pred == y).mean()),
        "thresholds": [round(float(t), 4) for t in th],
        "confusion": confusion_matrix(y, pred, labels=[0, 1, 2, 3, 4]).tolist(),
        "referable": {
            "auc": float(roc_auc_score(referable, p_ref)),
            "sensitivity_at_90spec": sens90,
            "specificity_at_90spec": spec90,
            "operating_point": t90,
            "prevalence": float(referable.mean()),
        },
        "sight_threatening": {
            "auc": float(roc_auc_score(sight_threatening, p_stdr)),
            "prevalence": float(sight_threatening.mean()),
        },
        "n": int(len(y)),
    }
