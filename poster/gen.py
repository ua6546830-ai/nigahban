#!/usr/bin/env python3
"""Nigahban conference poster. A-series portrait, 1680 x 2376 (prints clean to A0).
Metrics are read from reports/evaluation.json when it exists, so the poster can be
regenerated the moment training finishes without re-typing anything."""
import json, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
OUT  = ROOT / "project"
OUT.mkdir(exist_ok=True)

W, H = 1680, 3960   # 850 x 2004 mm roll-up banner, the standee format for a booth
INK, INK2 = "#0F1A1C", "#16262A"
PAPER, PAPER2 = "#F5F1E8", "#FBF8F1"
AMBER, AMBERINK, TEAL, RUST = "#E0953A", "#9A5416", "#14534F", "#A33A2A"
MUTED, LINE = "#4C5558", "#DCD3C2"
PORTFOLIO = "https://uzair-portfolio-murex.vercel.app/"

qn, qd = (ROOT.parent / "qr.txt").read_text().split("\n", 1)
QR_N, QR_D = int(qn), qd

# ---- metrics -------------------------------------------------------------
ev_path = ROOT.parent / "reports" / "evaluation.json"
ev = json.loads(ev_path.read_text()) if ev_path.exists() else None

def fmt(v, pct=False, dp=1):
    if v is None: return "—"
    return f"{v*100:.{dp}f}" if pct else f"{v:.{dp+2}f}"

if ev:
    dr = ev["dr"]["test"]; cf = ev["dr"]["conformal"]
    METRICS = [
        ("Quadratic weighted kappa", fmt(dr.get("qwk"), dp=1).lstrip("0") or "—", "agreement with the human grade"),
        ("Referable DR, AUC",        fmt(dr.get("referable_auc"), dp=1).lstrip("0"), "grade 2 and above"),
        ("Sensitivity at 90% spec.", fmt(dr.get("referable_sens_at_90spec"), pct=True) + "%", "the screening operating point"),
        ("Conformal coverage",       fmt(cf.get("coverage"), pct=True) + "%", f"target {int((1-cf.get('alpha',0.1))*100)}%, held on unseen data"),
        ("Specialist load removed",  f"{cf.get('workload',{}).get('specialist_load_reduction_pct', 0):.0f}%", "of screens resolved without an ophthalmologist"),
        ("Inference, mid-range CPU", "under 1 s", "offline, in the browser, no server"),
    ]
    STATUS = "Held-out EyePACS test set, 7,026 images, never seen in training or calibration."
else:
    METRICS = [(k, "—", s) for k, s in [
        ("Quadratic weighted kappa", "agreement with the human grade"),
        ("Referable DR, AUC", "grade 2 and above"),
        ("Sensitivity at 90% spec.", "the screening operating point"),
        ("Conformal coverage", "target 90%, held on unseen data"),
        ("Specialist load removed", "of screens resolved without an ophthalmologist"),
        ("Inference, mid-range CPU", "offline, in the browser, no server"),
    ]]
    STATUS = "Training in progress — final figures pending."

# ---- pieces --------------------------------------------------------------
def motif(size, op, color=AMBER, sw=2.2):
    return f'''<svg viewBox="0 0 400 400" width="{size}" height="{size}" aria-hidden="true" style="opacity:{op}">
<g fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round">
<circle cx="200" cy="200" r="178" stroke-width="{sw*1.4:.1f}"/><circle cx="286" cy="200" r="23"/>
<path d="M263 200 C 224 192, 180 160, 140 112"/><path d="M140 112 C 122 90, 104 76, 78 64"/>
<path d="M186 166 C 162 148, 128 140, 88 146"/><path d="M212 150 C 198 118, 190 86, 186 48"/>
<path d="M263 200 C 226 208, 182 240, 146 290"/><path d="M146 290 C 130 316, 112 334, 86 348"/>
<path d="M190 236 C 166 254, 130 262, 90 258"/><path d="M214 252 C 202 288, 196 322, 194 356"/>
<path d="M272 178 C 254 142, 238 112, 228 74"/><path d="M272 222 C 256 262, 244 296, 238 330"/>
<path d="M140 112 C 128 124, 112 130, 92 130"/><path d="M146 290 C 134 280, 118 274, 98 274"/>
</g></svg>'''

def kicker(t, c=AMBERINK):
    return f'<p style="margin:0 0 14px; font-size:19px; font-weight:600; letter-spacing:3.4px; text-transform:uppercase; color:{c}">{t}</p>'

def head(t, size=62, w=1180, c=INK):
    return (f'<h2 style="margin:0 0 22px; font-family:\'Newsreader\',Georgia,serif; font-size:{size}px;'
            f' font-weight:400; line-height:1.06; letter-spacing:-1.4px; color:{c}; max-width:{w}px">{t}</h2>')

def body(t, size=25, w=740, c=MUTED):
    return f'<p style="margin:0 0 16px; font-size:{size}px; line-height:1.56; color:{c}; max-width:{w}px">{t}</p>'

def stat(big, label, src=""):
    s = f'<p style="margin:8px 0 0; font-size:16px; line-height:1.4; color:{MUTED}">{src}</p>' if src else ""
    return f'''<div style="border-top:4px solid {AMBER}; padding:18px 0 0">
<p style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:84px; font-weight:400; line-height:.92; letter-spacing:-2.5px; color:{INK}">{big}</p>
<p style="margin:12px 0 0; font-size:21px; line-height:1.42; color:{INK}; font-weight:500">{label}</p>{s}</div>'''

def layer(n, title, text, accent):
    return f'''<div style="border-top:4px solid {accent}; padding:18px 0 0">
<p style="margin:0 0 10px; font-size:17px; font-weight:600; letter-spacing:2.6px; color:{accent}">{n}</p>
<p style="margin:0 0 10px; font-family:'Newsreader',Georgia,serif; font-size:33px; font-weight:500; line-height:1.14; color:{INK}">{title}</p>
<p style="margin:0; font-size:20px; line-height:1.52; color:{MUTED}">{text}</p></div>'''

def metric(label, value, sub):
    return f'''<div style="border-top:1px solid {LINE}; padding:16px 0 0">
<p style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:52px; font-weight:400; line-height:1; letter-spacing:-1.4px; color:{AMBERINK}">{value}</p>
<p style="margin:10px 0 0; font-size:19px; font-weight:600; color:{INK}; line-height:1.3">{label}</p>
<p style="margin:5px 0 0; font-size:16px; color:{MUTED}; line-height:1.4">{sub}</p></div>'''

QR = f'''<svg viewBox="0 0 {QR_N} {QR_N}" width="182" height="182" shape-rendering="crispEdges" role="img" aria-label="QR code linking to uzair-portfolio-murex.vercel.app">
<rect width="{QR_N}" height="{QR_N}" fill="{PAPER}"/><path d="{QR_D}" fill="{INK}"/></svg>'''

# ---- the poster ----------------------------------------------------------
P = 96
html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Nigahban — HealthaCon 2027 poster</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,300..700;1,6..72,300..600&family=Inter:wght@400;500;600;700&display=swap">
<style>body{{margin:0}}</style>
</helmet>

<div style="width:{W}px; height:{H}px; box-sizing:border-box; background:{PAPER}; font-family:'Inter',Arial,sans-serif; color:{INK}; position:relative; overflow:hidden; font-variant-numeric:tabular-nums">

  <!-- masthead -->
  <div style="background:{INK}; color:{PAPER}; padding:{P-24}px {P}px {P-18}px; position:relative; overflow:hidden">
    <div style="position:absolute; right:-150px; top:-170px">{motif(760, .15)}</div>
    <div style="position:relative">
      {kicker("HealthaCon 2027 &middot; PharmEvo &times; Technology Park &amp; Incubation Center, ICCBS, University of Karachi", AMBER)}
      <h1 style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:168px; font-weight:400; line-height:.9; letter-spacing:-5px">Nigahban</h1>
      <p style="margin:26px 0 0; font-family:'Newsreader',Georgia,serif; font-size:46px; font-weight:300; font-style:italic; line-height:1.26; max-width:1150px; color:{PAPER}">A retinal screen at the pharmacy counter — and an agent that makes sure the patient is actually treated.</p>
      <div style="width:150px; height:4px; background:{AMBER}; margin:34px 0 26px"></div>
      <p style="margin:0; font-size:23px; color:#9FB0B2; max-width:1080px; line-height:1.5">Offline diabetic-retinopathy grading with calibrated uncertainty, an agent that plans the referral in the patient's own language, and a registry that measures whether they went.</p>
    </div>
  </div>

  <!-- the problem -->
  <div style="padding:{P-28}px {P}px 0">
    {kicker("01 &nbsp;&nbsp;The problem")}
    {head("Pakistan is first in the world for diabetes, and last in the queue for eyes.", 66, 1420)}
    <div style="display:grid; grid-template-columns:repeat(4,1fr); gap:46px; margin:40px 0 0">
      {stat("34.5M", "adults living with diabetes", "IDF Diabetes Atlas, 11th ed., 2025")}
      {stat("31.4%", "age-standardised prevalence — the highest of any country", "IDF Diabetes Atlas, 11th ed.")}
      {stat("~15", "ophthalmologists per million people", "SEVA Foundation / national press")}
      {stat("&gt;70%", "of diabetics in clinic studies had never had a retinal exam", "Pakistani single-centre studies")}
    </div>
    <p style="margin:40px 0 0; font-size:27px; line-height:1.52; max-width:1420px; color:{INK}">Diabetic retinopathy is the leading cause of blindness in working-age adults, it is almost completely preventable when caught, and it is silent until it is not. Pakistan has no national screening programme. There is no cadre of screeners to build one with — but there are roughly eighty thousand pharmacies, and almost every person with diabetes walks into one every month.</p>
  </div>

  <!-- the insight -->
  <div style="margin:{P-30}px {P}px 0; background:{INK}; color:{PAPER}; padding:52px 56px; position:relative; overflow:hidden">
    <div style="position:absolute; right:-90px; bottom:-230px">{motif(520, .13)}</div>
    <div style="position:relative; display:grid; grid-template-columns:1.15fr 1fr; gap:60px; align-items:start">
      <div>
        {kicker("02 &nbsp;&nbsp;The insight", AMBER)}
        <p style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:60px; font-weight:400; font-style:italic; line-height:1.1; letter-spacing:-1.6px; color:{PAPER}">The algorithm was solved in 2016. The delivery never was.</p>
      </div>
      <div style="padding-top:46px">
        <p style="margin:0 0 18px; font-size:24px; line-height:1.58; color:#C8D2D3">Gulshan et al. reached 90.3% sensitivity and 98.1% specificity on EyePACS-1 a decade ago. Nothing since has changed that. What has not been built is the part after the finding: a screen that reaches the patient, admits when it does not know, and follows the referral to its end.</p>
        <p style="margin:0; font-size:19px; color:#7E9092; line-height:1.5">Gulshan V, et al. <i>JAMA</i>. 2016;316(22):2402–2410.</p>
      </div>
    </div>
  </div>

  <!-- how it works -->
  <div style="padding:{P-30}px {P}px 0">
    {kicker("03 &nbsp;&nbsp;How it works")}
    {head("Three layers. Only the first one is a model.", 62, 1200)}
    <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:52px; margin:36px 0 0">
      {layer("THE SENSOR", "A grader that fits in a browser tab", "MobileNetV3 trained on 25,290 EyePACS images with an ordinal-smoothed objective, plus an eight-class ocular model on ODIR-5K split by patient. 17 MB of ONNX, graded on the device, in under a second, with no connection.", AMBER)}
      {layer("THE RAILS", "Conformal prediction, not a softmax score", "Split conformal calibration returns the set of grades that cannot be ruled out, with coverage guaranteed on unseen data. A set of one is screened. A set of three is a patient the model has formally declined to grade, and that is a provable deferral policy rather than a threshold someone picked.", TEAL)}
      {layer("THE AGENT", "A plan built around the barrier, not the diagnosis", "The agent reads the confidence set, searches real Pakistani eye hospitals, and writes an urgency, a named clinic with its true cost, a spoken script in Urdu, Sindhi, Punjabi or Pashto, and a referral letter. When the patient does not attend, it is told the plan failed and must not repeat it.", RUST)}
    </div>
  </div>

  <!-- results -->
  <div style="margin:{P-30}px {P}px 0; background:{PAPER2}; border-top:4px solid {INK}; padding:46px 56px 50px">
    {kicker("04 &nbsp;&nbsp;Results")}
    <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:44px 54px; margin:26px 0 0">
      {"".join(metric(l, v, s) for l, v, s in METRICS)}
    </div>
    <p style="margin:34px 0 0; font-size:19px; color:{MUTED}; line-height:1.5">{STATUS}</p>
  </div>

  <!-- the endpoint + limits -->
  <div style="padding:{P-30}px {P}px 0; display:grid; grid-template-columns:1.25fr 1fr; gap:64px">
    <div>
      {kicker("05 &nbsp;&nbsp;The endpoint")}
      {head("We do not count scans. We count the patients who were seen.", 54, 820)}
      {body("Every screen is written to a registry, and the registry reports one number above the rest: <b style=\"color:"+INK+"\">referral completion rate</b> — the share of referred patients who actually reached a clinic. It is the number a screening programme lives or dies by, and it is the number almost no screening AI reports. A case manager lists who is overdue a call, and the agent re-plans around whatever stopped them.", 24, 820)}
    </div>
    <div>
      {kicker("06 &nbsp;&nbsp;Stated plainly", RUST)}
      <p style="margin:0 0 14px; font-size:23px; line-height:1.5; color:{INK}; font-weight:500">What this is not.</p>
      <ul style="margin:0; padding:0; list-style:none; max-width:560px">
        {"".join(f'<li style="position:relative; padding:0 0 13px 30px; font-size:20px; line-height:1.48; color:{MUTED}"><span style="position:absolute; left:0; top:-2px; color:{RUST}; font-size:24px">&times;</span>{t}</li>' for t in [
          "Not a registered medical device, and not a diagnosis.",
          "Not yet validated on Pakistani eyes — EyePACS and ODIR are both out-of-country. A local validation set is Phase&nbsp;1, not a footnote.",
          "Not a replacement for a dilated examination by an ophthalmologist.",
          "No published Pakistani referral-adherence baseline exists to compare against. Establishing one is part of the work."])}
      </ul>
    </div>
  </div>

  <!-- footer -->
  <div style="position:absolute; left:0; right:0; bottom:0; background:{INK}; color:#9FB0B2; padding:48px {P}px 58px; display:flex; justify-content:space-between; align-items:flex-end; gap:60px">
    <div>
      <p style="margin:0 0 16px; font-family:'Newsreader',Georgia,serif; font-size:40px; font-weight:300; font-style:italic; color:{PAPER}">Nigahban — نگہبان — guardian.</p>
      <p style="margin:0; font-size:23px; line-height:1.5; color:{PAPER}"><b style="font-weight:600">Dr Uzair Ahmad, R.Ph.</b> &nbsp;·&nbsp; Pharmacist and independent builder</p>
      <p style="margin:8px 0 0; font-size:21px; color:{AMBER}">uzair-portfolio-murex.vercel.app</p>
      <p style="margin:18px 0 0; font-size:18px; color:#6E7D7F; max-width:820px; line-height:1.5">Built solo. Looking for an ophthalmologist to own clinical governance and an engineer to own the capture rig.</p>
    </div>
    <div style="text-align:right">
      <div style="background:{PAPER}; padding:14px; display:inline-block">{QR}</div>
      <p style="margin:12px 0 0; font-size:17px; letter-spacing:2.2px; color:#6E7D7F">SCAN FOR THE LIVE DEMO</p>
    </div>
  </div>

</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>'''

(OUT / "Main.dc.html").write_text(html)

canvas = {
    "v": 3,
    "createdOnFiles": {"v": 1, "at": "2026-12-11T13:05:00Z"},
    "title": "Nigahban — HealthaCon poster",
    "launch": {"view": "canvas"},
    "pages": [],
    "boards": {"Main.dc.html": {"x": 0, "y": 0, "w": W, "h": H, "title": "Roll-up banner — 850 × 2000 mm"}},
    "order": ["Main.dc.html"],
    "notes": {"t1": {"x": 0, "y": -220, "text": f"Nigahban poster — {W} × {H} px = 850 × 2004 mm roll-up banner", "kind": "title1", "maxW": W}},
    "designSystems": [],
}
(OUT / "canvas.json").write_text(json.dumps(canvas, indent=2))
print("poster written:", (OUT / "Main.dc.html").stat().st_size, "bytes; metrics:", "real" if ev else "pending")
