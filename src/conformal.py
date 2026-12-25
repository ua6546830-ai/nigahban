"""Split-conformal prediction and a specialist-deferral policy.

Why this matters more here than accuracy:
Pakistan has roughly 15 ophthalmologists per million people. The scarce
resource is not model capacity, it is specialist attention. A screening tool
is therefore only useful if it can say, with a guarantee rather than a vibe,
"these I am sure about, send me only the rest".

Split conformal prediction gives exactly that: calibrated on a held-out split,
the prediction SET contains the true grade with probability >= 1 - alpha,
whatever the model's own miscalibration. Everything a single-label argmax
hides -- the ambiguous cases -- becomes visible as a set of size > 1, and
those are the ones a human should see.
"""
import numpy as np


def calibrate(probs_cal: np.ndarray, y_cal: np.ndarray, alpha: float = 0.10) -> float:
    """LAC / threshold conformal: return qhat such that {k: p_k >= 1-qhat} covers 1-alpha."""
    n = len(y_cal)
    scores = 1.0 - probs_cal[np.arange(n), y_cal]          # nonconformity of the truth
    level = np.ceil((n + 1) * (1 - alpha)) / n
    return float(np.quantile(scores, min(level, 1.0), method="higher"))


def predict_sets(probs: np.ndarray, qhat: float) -> np.ndarray:
    """Boolean [N,K] membership matrix of the conformal prediction sets."""
    return probs >= (1.0 - qhat)


def evaluate(probs: np.ndarray, y: np.ndarray, qhat: float) -> dict:
    sets = predict_sets(probs, qhat)
    sizes = sets.sum(1)
    covered = sets[np.arange(len(y)), y]
    singleton = sizes == 1
    # Accuracy where one grade is left. Not the counter rule: see goes_home().
    keep_acc = float((probs[singleton].argmax(1) == y[singleton]).mean()) if singleton.any() else float("nan")
    base_acc = float((probs.argmax(1) == y).mean())
    return {
        "qhat": qhat,
        "empirical_coverage": float(covered.mean()),
        "mean_set_size": float(sizes.mean()),
        "set_size_histogram": np.bincount(sizes, minlength=probs.shape[1] + 1).tolist(),
        "auto_cleared_fraction": float(singleton.mean()),
        "accuracy_on_auto_cleared": keep_acc,
        "accuracy_if_no_deferral": base_acc,
        "deferred_fraction": float(1 - singleton.mean()),
        "n": int(len(y)),
    }


def goes_home(probs: np.ndarray, qhat: float) -> np.ndarray:
    """The counter rule: home only if one grade is left and it is 0 or 1.

    A single grade of 2, 3 or 4 is a confident answer, and the answer is that
    the patient needs an ophthalmologist. It is not a case resolved without one.
    """
    sets = predict_sets(probs, qhat)
    return (sets.sum(1) == 1) & (sets.argmax(1) <= 1)


def workload(probs: np.ndarray, y: np.ndarray, qhat: float) -> dict:
    """The counter rule, in the numbers that matter to a health system."""
    home, ref, severe = goes_home(probs, qhat), y >= 2, y >= 3
    per = lambda m: round(1000 * float(m.mean()))
    return {
        "screens": 1000,
        "sent_home": per(home),
        "sent_home_missed_referable": per(home & ref),
        "sent_to_ophthalmologist": 1000 - per(home),
        "sensitivity_referable": round(float((~home & ref).sum() / ref.sum()), 4),
        "sensitivity_sight_threatening": round(float((~home & severe).sum() / severe.sum()), 4),
    }
