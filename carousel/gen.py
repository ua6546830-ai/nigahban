#!/usr/bin/env python3
"""Nigahban Instagram carousel — 8 artboards, 1080 x 1350.
Same identity as the deck, the manual and the banner: Newsreader over Inter,
bone paper, deep ink, amber. Metrics are read from reports/evaluation.json
when it exists, so slide 4 fills itself once training finishes."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
OUT  = ROOT / "project"
OUT.mkdir(exist_ok=True)
W, H = 1080, 1350

INK, PAPER, PAPER2 = "#0F1A1C", "#F5F1E8", "#FBF8F1"
AMBER, AMBERINK, TEAL, RUST = "#E0953A", "#9A5416", "#14534F", "#A33A2A"
MUTED, MUTEDD, LINE = "#4C5558", "#9FB0B2", "#DCD3C2"
FONTS = ("https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght"
         "@0,6..72,300..700;1,6..72,300..600&family=Inter:wght@400;500;600;700&display=swap")

ev_path = ROOT.parent / "reports" / "evaluation.json"
ev = json.loads(ev_path.read_text()) if ev_path.exists() else None
if ev:
    dr, cf = ev["dr"]["test"], ev["dr"]["conformal"]
    SENSOR_STAT  = f"{dr['referable_auc']:.3f}".lstrip("0")
    SENSOR_LABEL = "AUC for referable retinopathy, on 7,026 held-out images it had never seen"
    RAILS_STAT   = f"{cf['coverage']*100:.0f}%"
    RAILS_LABEL  = "of patients had their true grade inside the set it returned — against a 90% target it was calibrated to"
else:
    SENSOR_STAT, SENSOR_LABEL = "—", "AUC for referable retinopathy — final training run in progress"
    RAILS_STAT,  RAILS_LABEL  = "90%", "the coverage it is calibrated to hold on data it has never seen"


def motif(size, op, color=AMBER, sw=2.4):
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


def slide(path, n, title, dark, inner, kicker, lang="en"):
    bg, fg = (INK, PAPER) if dark else (PAPER, INK)
    kick_c = AMBER if dark else AMBERINK
    idx_c  = "#6E7D7F" if dark else MUTED
    return path, f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="{FONTS}">
<style>body{{margin:0}}</style>
</helmet>
<div style="width:{W}px; height:{H}px; box-sizing:border-box; padding:84px 80px 76px; background:{bg}; color:{fg}; font-family:'Inter',Arial,sans-serif; display:flex; flex-direction:column; position:relative; overflow:hidden; font-variant-numeric:tabular-nums">
  <div style="display:flex; justify-content:space-between; align-items:baseline; position:relative">
    <p style="margin:0; font-size:21px; font-weight:600; letter-spacing:3.4px; text-transform:uppercase; color:{kick_c}">{kicker}</p>
    <p style="margin:0; font-size:21px; font-weight:600; letter-spacing:2.6px; color:{idx_c}">{n}&thinsp;/&thinsp;8</p>
  </div>
{inner}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
  renderVals() {{ return {{}}; }}
}}
</script>
</body>
</html>'''


def h1(t, size=98, c=None, ls=-3.6):
    c = c or INK
    return (f'<h1 style="margin:0; font-family:\'Newsreader\',Georgia,serif; font-size:{size}px;'
            f' font-weight:400; line-height:.98; letter-spacing:{ls}px; color:{c}">{t}</h1>')

def h2(t, size=86, c=None, ls=-3.0, italic=False):
    c = c or INK
    st = "italic" if italic else "normal"
    return (f'<h2 style="margin:0; font-family:\'Newsreader\',Georgia,serif; font-size:{size}px;'
            f' font-weight:400; font-style:{st}; line-height:1.0; letter-spacing:{ls}px; color:{c}">{t}</h2>')

def p(t, size=34, c=None, mt=30, lh=1.42, w=600):
    c = c or MUTED
    return f'<p style="margin:{mt}px 0 0; font-size:{size}px; font-weight:{w}; line-height:{lh}; color:{c}">{t}</p>'

def rule(c=AMBER, w=120, mt=34, mb=0):
    return f'<div style="width:{w}px; height:5px; background:{c}; margin:{mt}px 0 {mb}px"></div>'

B_INK   = "<b style='color:" + INK + "; font-weight:600'>"
B_PAPER = "<b style='color:" + PAPER + "; font-weight:600'>"


def rows(items, dark=False, accent=None):
    accent = accent or AMBER
    line = "#26393C" if dark else LINE
    tc   = PAPER if dark else INK
    sc   = "#9FB0B2" if dark else MUTED
    out = []
    for i, (big, small) in enumerate(items):
        top = f"border-top:2px solid {line}; " if i else f"border-top:4px solid {accent}; "
        out.append(f'''<div style="{top}padding:26px 0 24px">
<p style="margin:0; font-size:36px; font-weight:600; line-height:1.3; color:{tc}">{big}</p>
<p style="margin:9px 0 0; font-size:27px; line-height:1.4; color:{sc}">{small}</p></div>''')
    return "".join(out)

def big_stat(value, label, dark=False, c=None):
    c = c or (AMBER if dark else AMBERINK)
    lc = "#9FB0B2" if dark else MUTED
    return f'''<div style="margin:0">
<p style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:170px; font-weight:400; line-height:.84; letter-spacing:-7px; color:{c}">{value}</p>
<p style="margin:22px 0 0; font-size:29px; line-height:1.38; color:{lc}">{label}</p></div>'''

def grow(x=""):
    return f'<div style="flex-grow:1; display:flex; flex-direction:column; justify-content:center">{x}</div>'

def foot(t, dark=False):
    c = "#6E7D7F" if dark else MUTED
    return f'<p style="margin:auto 0 0; font-size:25px; font-weight:500; letter-spacing:.3px; color:{c}">{t}</p>'


SLIDES = []

# 1 — hook ------------------------------------------------------------------
SLIDES.append(slide("Main.dc.html", 1, "Hook — a retinal screen at the pharmacy counter", True,
  f'''<div style="position:absolute; right:-230px; top:140px">{motif(840, .13)}</div>
  <div style="position:relative; display:flex; flex-direction:column; height:100%">
  <div style="flex-grow:1; display:flex; flex-direction:column; justify-content:center; padding-bottom:40px">
  {h1("I trained an AI to catch diabetic blindness.", 104, PAPER, -4.0)}
  {rule(AMBER, 130, 44)}
  {p("Then I built the part everyone skips: the bit that gets the patient actually treated.", 38, PAPER, 40, 1.34, 300)}
  </div>
  {foot("Swipe &rarr;", True)}
  </div>''',
  "Built for HealthaCon 2027"))

# 2 — the problem -----------------------------------------------------------
SLIDES.append(slide("S2.dc.html", 2, "Pakistan is first in the world for diabetes", False,
  f'''{grow(f"""
  {h2("Pakistan is first in the world for diabetes.", 84)}
  <div style="margin:46px 0 0">{rows([
    ("34.5 million adults", "live with diabetes in Pakistan today &mdash; 70.2 million projected by 2050."),
    ("31.4% of adults", "the highest age-standardised rate of any country on earth."),
    ("More than 70%", "of diabetics in Pakistani clinic studies had never had a retinal exam."),
  ])}</div>""")}
  {foot("IDF Diabetes Atlas, 11th ed. &middot; Pakistani single-centre studies")}''',
  "01 &nbsp; The problem"))

# 3 — the gap ---------------------------------------------------------------
SLIDES.append(slide("S3.dc.html", 3, "The algorithm was solved in 2016", True,
  f'''<div style="position:absolute; left:-280px; bottom:-220px">{motif(760, .11)}</div>
  <div style="position:relative; display:flex; flex-direction:column; height:100%">
  {grow(f"""
  {h2("The algorithm was solved in 2016. The delivery never was.", 80, PAPER, -2.8, True)}
  {rule(AMBER, 130, 46)}
  {p("Google hit 90.3% sensitivity on this exact task a decade ago, in JAMA. Nothing since has changed that. What nobody has built is the part after the finding &mdash; in a country with roughly 15 ophthalmologists per million people and no national screening programme at all.", 32, "#C8D2D3", 42, 1.46)}
  """)}
  {foot("Gulshan V, et al. JAMA. 2016;316(22):2402&ndash;2410.", True)}
  </div>''',
  "02 &nbsp; The gap"))

# 4 — the sensor ------------------------------------------------------------
SLIDES.append(slide("S4.dc.html", 4, "The sensor — a grader that fits in a browser tab", False,
  f'''{grow(f"""
  {h2("A grader small enough to live in a browser tab.", 76)}
  <div style="margin:44px 0 0">{rows([
    ("25,290 real retina photographs", "from the public EyePACS screening set, graded 0&ndash;4 by human readers."),
    ("MobileNetV3, 4.2M parameters", "17&nbsp;MB of ONNX. Graded on the device, offline, in under a second."),
    ("A second model for the rest of the eye", "cataract, glaucoma, AMD and hypertensive retinopathy, from ODIR-5K."),
  ], accent=AMBER)}</div>
  <p style="margin:34px 0 0; font-family:'Newsreader',Georgia,serif; font-size:78px; font-weight:400; line-height:1; letter-spacing:-2.6px; color:{AMBERINK}">{SENSOR_STAT}</p>
  <p style="margin:14px 0 0; font-size:27px; line-height:1.38; color:{MUTED}">{SENSOR_LABEL}</p>
  """)}''',
  "03 &nbsp; The sensor"))

# 5 — the rails -------------------------------------------------------------
SLIDES.append(slide("S5.dc.html", 5, "The rails — it knows when it does not know", False,
  f'''{grow(f"""
  {h2("It is allowed to say &ldquo;I don&rsquo;t know&rdquo;.", 88)}
  {p(f"Most screening AI returns one grade and a confidence number nobody can check. Nigahban returns the {B_INK}set</b> of grades it cannot rule out &mdash; and that set comes with a mathematical coverage guarantee, not a vibe.", 32, MUTED, 34, 1.46)}
  <div style="margin:38px 0 0; display:flex; gap:26px">
    <div style="flex:1; border-top:4px solid {TEAL}; padding:22px 0 0">
      <p style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:50px; color:{TEAL}; letter-spacing:-1px">&#123;2&#125;</p>
      <p style="margin:14px 0 0; font-size:27px; line-height:1.35; color:{INK}; font-weight:500">One grade. Screened at the counter.</p>
    </div>
    <div style="flex:1; border-top:4px solid {RUST}; padding:22px 0 0">
      <p style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:50px; color:{RUST}; letter-spacing:-1px">&#123;1,2,3&#125;</p>
      <p style="margin:14px 0 0; font-size:27px; line-height:1.35; color:{INK}; font-weight:500">Three grades. The model has formally declined. A human reads it.</p>
    </div>
  </div>
  <p style="margin:36px 0 0; font-size:28px; line-height:1.4; color:{MUTED}"><b style="color:{INK}; font-weight:600">{RAILS_STAT}</b> &mdash; {RAILS_LABEL}.</p>
  """)}''',
  "04 &nbsp; The rails"))

# 6 — the agent -------------------------------------------------------------
SLIDES.append(slide("S6.dc.html", 6, "The agent — a plan built around the barrier", True,
  f'''<div style="position:absolute; right:-250px; bottom:-200px">{motif(700, .11)}</div>
  <div style="position:relative; display:flex; flex-direction:column; height:100%">
  {grow(f"""
  {h2("A referral slip is not a plan.", 92, PAPER, -3.2)}
  {p("So an agent writes one. It reads the confidence set rather than the grade, searches real Pakistani eye hospitals, and designs around whatever the patient says will actually stop them going.", 32, "#C8D2D3", 36, 1.46)}
  <div style="margin:40px 0 0">{rows([
    ("A named clinic, with its real cost", "LRBT, Al-Shifa Trust, SIOVS, Al-Ibrahim &mdash; and it is told it may not invent one."),
    ("A script in the patient&rsquo;s language", "Urdu, Sindhi, Punjabi or Pashto, spoken aloud by the phone."),
    ("A re-plan when they do not go", "the agent is told the last plan failed and may not repeat it."),
  ], dark=True)}</div>
  """)}
  </div>''',
  "05 &nbsp; The agent"))

# 7 — honest limits ---------------------------------------------------------
SLIDES.append(slide("S7.dc.html", 7, "What it cannot do yet", False,
  f'''{grow(f"""
  {h2("What it cannot do &mdash; yet.", 92, INK, -3.2)}
  <div style="margin:44px 0 0">{rows([
    ("Trained on American and Chinese eyes", "EyePACS and ODIR. It must be revalidated on Pakistani retinas before any clinical claim, and that is Phase&nbsp;1, not a footnote."),
    ("It triages. It does not diagnose.", "Not a registered device. Every amber and red case goes to an ophthalmologist."),
    ("It refuses blurred and dark photographs", "instead of guessing at them &mdash; which is the single most dangerous thing a screening tool can do."),
  ], accent=RUST)}</div>
  """)}
  {foot("A model you cannot name the limits of is not one you should trust.")}''',
  "06 &nbsp; Stated plainly", ))

# 8 — close -----------------------------------------------------------------
SLIDES.append(slide("S8.dc.html", 8, "We do not count scans. We count patients who were seen.", True,
  f'''<div style="position:absolute; right:-200px; top:-150px">{motif(780, .13)}</div>
  <div style="position:relative; display:flex; flex-direction:column; height:100%">
  {grow(f"""
  {h2("We do not count scans. We count the patients who were seen.", 76, PAPER, -2.6)}
  {rule(AMBER, 130, 44)}
  {p(f"Every screen writes to a registry, and the registry reports one number: {B_PAPER}referral completion rate</b>. Not sensitivity. Not scans performed. Whether the patient was actually treated.", 32, "#C8D2D3", 40, 1.46)}
  """)}
  <div style="border-top:2px solid #26393C; padding:30px 0 0">
    <p style="margin:0; font-family:'Newsreader',Georgia,serif; font-size:46px; font-weight:300; font-style:italic; color:{PAPER}">Nigahban &mdash; &#1606;&#1711;&#1729;&#1576;&#1575;&#1606; &mdash; guardian.</p>
    <p style="margin:22px 0 0; font-size:29px; font-weight:600; color:{PAPER}">Dr Uzair Ahmad, R.Ph.</p>
    <p style="margin:8px 0 0; font-size:27px; color:{AMBER}">uzair-portfolio-murex.vercel.app</p>
  </div>
  </div>''',
  "07 &nbsp; The endpoint"))

# ---------------------------------------------------------------------------
titles = ["1 — Hook", "2 — The problem", "3 — The gap", "4 — The sensor",
          "5 — The rails", "6 — The agent", "7 — Honest limits", "8 — Close"]
boards, order = {}, []
for i, (path, html) in enumerate(SLIDES):
    (OUT / path).write_text(html)
    boards[path] = {"x": i * (W + 80), "y": 0, "w": W, "h": H, "title": titles[i]}
    order.append(path)

canvas = {
    "v": 3,
    "createdOnFiles": {"v": 1, "at": "2026-12-11T12:20:00Z"},
    "title": "Nigahban — Instagram carousel",
    "launch": {"view": "canvas"},
    "pages": [],
    "boards": boards,
    "order": order,
    "notes": {"t1": {"x": 0, "y": -260,
                     "text": "Nigahban — 8-slide carousel (1080 × 1350)",
                     "kind": "title1", "maxW": 8 * (W + 80) - 80}},
    "designSystems": [],
}
(OUT / "canvas.json").write_text(json.dumps(canvas, indent=2))
print("carousel:", len(SLIDES), "slides; metrics:", "real" if ev else "pending")
