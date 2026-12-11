#!/usr/bin/env python3
"""Writes the three deck slides that depend on the training run:
model, results and demo. Run again after reports/evaluation.json appears."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
S    = ROOT / "project" / "slides"
ev_p = ROOT.parent / "reports" / "evaluation.json"
ev   = json.loads(ev_p.read_text()) if ev_p.exists() else None

def pc(v, dp=1):  return "—" if v is None else f"{v*100:.{dp}f}%"
def f3(v):        return "—" if v is None else f"{v:.3f}".lstrip("0")

if ev:
    dr, cf = ev["dr"]["test"], ev["dr"]["conformal"]
    oc  = ev.get("ocular", {}).get("test", {})
    wl  = cf.get("workload", {})
    STATUS = ("Held-out EyePACS test split — 7,026 images never seen in training, "
              "threshold fitting or conformal calibration.")
    RESULTS = [
        ("Quadratic weighted kappa", f3(dr.get("qwk")), "Agreement with the human grade across all five grades. Accuracy is meaningless here: 73% of the set is grade 0."),
        ("Referable DR (grade ≥ 2), AUC", f3(dr.get("referable_auc")), "The decision a screening programme actually makes: does this person need an ophthalmologist?"),
        ("Sensitivity at 90% specificity", pc(dr.get("referable_sens_at_90spec")), "The operating point we would ship. A false alarm costs a clinic visit; a miss costs an eye."),
        ("Sight-threatening (grade ≥ 3), AUC", f3(dr.get("sight_threatening_auc")), "The cases that cannot wait three months."),
        ("Ocular disease, macro AUC", f3(oc.get("macro_auc")), "Eight classes on ODIR-5K, split by patient. Cataract, glaucoma, AMD, hypertensive and myopic change."),
        ("Ocular disease, macro F1", f3(oc.get("macro_f1")), "Macro, not weighted — the rare classes are not allowed to hide behind the common ones."),
    ]
    CONF = [
        ("Target coverage", pc(1 - cf.get("alpha", 0.10), 0), "What we calibrated for, α = 0.10."),
        ("Achieved coverage", pc(cf.get("coverage")), "On data the calibration never saw. Distribution-free: no assumption about the model being right."),
        ("Mean set size", f"{cf.get('mean_set_size', 0):.2f}", "How many grades it cannot rule out, on average."),
        ("Auto-cleared", pc(cf.get("singleton_rate")), "Singleton sets — screened at the counter with no specialist."),
    ]
    LOAD = (f"{wl.get('sent_to_ophthalmologist', 0)}",
            f"specialists consumed per 1,000 screens — {wl.get('specialist_load_reduction_pct', 0):.0f}% of the queue resolved without one")
else:
    STATUS = "Final training run in progress — figures land on the held-out test split."
    RESULTS = [(k, "—", s) for k, _, s in [
        ("Quadratic weighted kappa", "", "Agreement with the human grade across all five grades."),
        ("Referable DR (grade ≥ 2), AUC", "", "Does this person need an ophthalmologist?"),
        ("Sensitivity at 90% specificity", "", "The operating point we would ship."),
        ("Sight-threatening (grade ≥ 3), AUC", "", "The cases that cannot wait."),
        ("Ocular disease, macro AUC", "", "Eight classes on ODIR-5K, split by patient."),
        ("Ocular disease, macro F1", "", "Macro, not weighted."),
    ]]
    CONF = [(k, "—", s) for k, s in [
        ("Target coverage", "α = 0.10."), ("Achieved coverage", "On data the calibration never saw."),
        ("Mean set size", "How many grades it cannot rule out."), ("Auto-cleared", "Singleton sets.")]]
    LOAD = ("—", "specialists consumed per 1,000 screens")

def card(k, h, p, flex=1):
    return (f'<div class="card" style="flex:{flex}"><p class="num">{k}</p>'
            f'<h3>{h}</h3><p>{p}</p></div>')

def stat_card(label, value, note):
    return (f'<div class="card" style="flex:1"><p class="num">{label}</p>'
            f'<h3 style="font-size:58px; letter-spacing:-1.6px">{value}</h3><p>{note}</p></div>')

# ── model ────────────────────────────────────────────────────────────────
(S / "model.html").write_text(f'''<section id="model" data-transition="fade">
<p class="eyebrow">The model</p>
<h2 style="width:1560px">Not the most accurate backbone. The one that runs on the phone they already own.</h2>
<div class="cards">
{card("BACKBONE", "MobileNetV3-Large", "4.2 M parameters, ImageNet-pretrained. Benchmarked here at 38.1 images per second against EfficientNet-B0&rsquo;s 18.9 on the same four cores.")}
{card("OBJECTIVE", "Ordinal-smoothed", "Grade 3 mistaken for grade 4 is not the same error as grade 3 mistaken for grade 0, so the loss does not treat them alike.")}
{card("IMBALANCE", "1 / &radic;frequency", "The raw set is 73% grade 0. Full rebalancing destroys calibration, which conformal prediction then depends on, so we rebalance by the square root.")}
{card("DECODING", "Expected grade", "&Sigma;&nbsp;i&middot;p&#7522;, with cut points fitted on validation by coordinate ascent &mdash; because the grades are ordered and argmax throws that away.")}
</div>
<p class="lede" style="width:1700px">Identical preprocessing in Python and JavaScript: the browser crops, pads and normalises the retina exactly as training did. A 7&times;7 class-activation map rides out as a second ONNX output, so the pharmacist can see where it looked.</p>
<p class="folio"></p>
<aside>The defensible answer to &ldquo;why not a bigger model&rdquo; is that the constraint is the product. A transformer that needs a server has not solved the Pakistani problem; it has moved it.</aside>
</section>''')

# ── results ──────────────────────────────────────────────────────────────
rows = "".join(
    f'<tr><td style="width:460px">{k}</td>'
    f'<td style="width:220px; font-family:\'Newsreader\',Georgia,serif; font-size:44px; color:var(--amber-ink, #9A5416)">{v}</td>'
    f'<td>{s}</td></tr>' for k, v, s in RESULTS)

(S / "results.html").write_text(f'''<section id="results" data-transition="fade">
<p class="eyebrow">Results</p>
<h2 style="width:1500px">What it actually does, on images it has never seen.</h2>
<table style="width:1700px; border-collapse:collapse; font-size:26px; line-height:1.4">
<tbody>{rows}</tbody>
</table>
<p class="source" style="width:1180px">{STATUS}</p>
<p class="folio"></p>
<aside>Lead with kappa and referable AUC, never accuracy &mdash; and say why out loud, because the first person to ask &ldquo;what is the accuracy?&rdquo; is testing whether you know that accuracy is the wrong question at 73% prevalence.</aside>
</section>''')

# ── demo ─────────────────────────────────────────────────────────────────
(S / "demo.html").write_text(f'''<section id="demo" class="dark" data-transition="fade">
<p class="eyebrow">Live</p>
<h2 style="width:1560px">It is not a mockup. Open it on a phone, turn the network off, screen an eye.</h2>
<div class="cards">
{card("SCREEN THE EYE", "Offline, on the device", "Drop a retina photograph. It is cropped, gated for focus and exposure, graded, and the attention map is drawn &mdash; with no connection and nothing uploaded.")}
{card("PLAN THE REFERRAL", "Watch the agent work", "Every tool call is printed as it happens: it reads the result, searches the clinic directory, weighs urgency against the confidence set, writes the script and the letter.")}
{card("FOLLOW IT UP", "The number that matters", "The registry reports referral completion rate, and the case manager lists whoever is overdue a call.")}
</div>
<div class="cards" style="margin-top:8px">
{stat_card("SPECIALIST LOAD", LOAD[0], LOAD[1])}
{stat_card("MODEL SIZE", "17 MB", "downloaded once, then cached. After that the tool works in load-shedding and in dead zones.")}
{stat_card("PER-SCAN COST", "zero", "there is no server to call, so the marginal cost of the hundred-thousandth screen is the same as the first.")}
</div>
<p class="folio"></p>
<aside>Do the demo live, and do it with the network off. The single most persuasive thing in the room is switching off the wifi and grading an eye anyway.</aside>
</section>''')

print("wrote model.html, results.html, demo.html —", "with metrics" if ev else "placeholders")
