#!/usr/bin/env python3
"""Nigahban Instagram carousel — 8 artboards at 1080 x 1350.

Built in Uzair Ahmad's own brand system, taken from the Rx Decoded / Desi Dawai
Myths / Beyond the Counter carousels: brand blue #3F6DFF, off-white #F1F1EF and
near-black #0A0D15, Poppins titles over Inter body, Playfair Display italic for
the one emphasised word, the blue cross chip and series name top left, the
counter top right, the name and handle in the footer, and the 3D mascot.

Metrics are read from reports/evaluation.json when it exists, so slides 4 and 5
fill themselves the moment training finishes."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
OUT  = ROOT / "project"
OUT.mkdir(exist_ok=True)
W, H = 1080, 1350

# ---- the brand ----------------------------------------------------------
BLUE, DEEP, LIGHTBLUE = "#3F6DFF", "#2346C9", "#7EA2FF"
PAPER, INK_D   = "#F1F1EF", "#0A0D15"
INK, MUTE      = "#10131C", "#5B6275"
INK_ON_D, MUTE_ON_D = "#E8ECF6", "#9AA6C4"
RED, GREEN     = "#E0413B", "#16A34A"
DARK_BG = ("radial-gradient(1100px 820px at 88% -8%, #1C2C5A 0%, "
           "#121B32 38%, #0A0D15 72%)")
NAME, HANDLE = "Uzair Ahmad &middot; Pharm.D", "@dr.uzair.m.ahmad"
# Uzair's own character art, from his video-studio library: background-removed
# cut-outs, 520px tall, one pose per beat. Four of the eight slides carry him --
# the cover, the close, and the two layers he is explaining -- because a mascot
# on every slide stops being a presence and becomes wallpaper.
POSE = {
    "present":     "/_blob/feca71f7bcb85368bf6c50ff985f1eb5",  # arms open, lab coat
    "tablet":      "/_blob/6bd0ab7a4d1919404698fdea4a780d43",  # reading a tablet
    "ai":          "/_blob/7e3e40993acc0fb27be4aa25ae434c61",  # holding an AI hologram
    "wave":        "/_blob/91ab10fd8906294f772d120d8e3d0c09",  # waving goodbye
    "point-right": "/_blob/a32d4b735bfa18d29ea5ed2546316baf",  # pointing
    "idea":        "/_blob/37fd1077cb29f41152eee2a0dea5ba1f",  # finger up
}

FONTS = ("https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800"
         "&family=Inter:wght@400;500;600"
         "&family=Playfair+Display:ital,wght@1,700"
         "&family=Noto+Nastaliq+Urdu:wght@400;600&display=swap")

# ---- metrics ------------------------------------------------------------
ev_path = ROOT.parent / "reports" / "evaluation.json"
ev = json.loads(ev_path.read_text()) if ev_path.exists() else None
if ev:
    dr, cf = ev["dr"]["test"], ev["dr"]["conformal"]
    SENSOR_STAT  = f"{dr['referable_auc']:.3f}".lstrip("0")
    SENSOR_LABEL = "AUC for referable retinopathy, on 7,026 held-out images it had never seen."
    RAILS_STAT   = f"{cf['coverage']*100:.0f}%"
    RAILS_LABEL  = ("of patients had their true grade inside the set it returned, "
                    "against the 90% it was calibrated for.")
else:
    SENSOR_STAT, SENSOR_LABEL = None, "AUC for referable retinopathy lands here. Final training run in progress."
    RAILS_STAT,  RAILS_LABEL  = "90%", "the coverage it is calibrated to hold on data it has never seen."

# ---- parts --------------------------------------------------------------
def cross(size=28, col="#FFFFFF"):
    b = size * 0.30
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true">'
            f'<path d="M10.2 3h3.6v7.2H21v3.6h-7.2V21h-3.6v-7.2H3v-3.6h7.2z" fill="{col}"/></svg>')

def chipicon(glyph, bg, size=62):
    return (f'<span style="flex:none; width:{size}px; height:{size}px; border-radius:16px; '
            f'background:{bg}; display:flex; align-items:center; justify-content:center; '
            f'color:#fff; font-family:\'Inter\',Arial,sans-serif; font-size:{int(size*0.52)}px; '
            f'font-weight:600; line-height:1">{glyph}</span>')

def header(series, n, dark):
    mute = MUTE_ON_D if dark else MUTE
    ink  = INK_ON_D if dark else INK
    return f'''<div style="display:flex; justify-content:space-between; align-items:center">
  <div style="display:flex; align-items:center; gap:22px">
    <span style="width:52px; height:52px; border-radius:15px; background:{BLUE}; display:flex; align-items:center; justify-content:center">{cross(28)}</span>
    <span style="font-family:'Poppins',Arial,sans-serif; font-size:30px; font-weight:600; letter-spacing:-.2px; color:{ink}">{series}</span>
  </div>
  <span style="font-family:'Inter',Arial,sans-serif; font-size:29px; font-weight:400; color:{mute}">{n}/8</span>
</div>'''

def footer(right, dark):
    mute = MUTE_ON_D if dark else MUTE
    return f'''<div style="display:flex; justify-content:space-between; align-items:center; font-family:'Inter',Arial,sans-serif; font-size:25px; color:{mute}">
  <span>{NAME}</span><span>{right}</span>
</div>'''

def eyebrow(t, dark, col=None):
    col = col or (LIGHTBLUE if dark else BLUE)
    return (f'<p style="margin:0 0 26px; font-family:\'Poppins\',Arial,sans-serif; font-size:30px; '
            f'font-weight:600; letter-spacing:-.1px; color:{col}">{t}</p>')

def head(t, dark, size=104, lh=0.98, ls=-3.6):
    ink = INK_ON_D if dark else INK
    return (f'<h1 style="margin:0; font-family:\'Poppins\',Arial,sans-serif; font-size:{size}px; '
            f'font-weight:800; line-height:{lh}; letter-spacing:{ls}px; color:{ink}">{t}</h1>')

def sub(t, dark, size=44, mt=34, lh=1.36, col=None):
    col = col or (MUTE_ON_D if dark else MUTE)
    return (f'<p style="margin:{mt}px 0 0; font-family:\'Inter\',Arial,sans-serif; font-size:{size}px; '
            f'font-weight:400; line-height:{lh}; color:{col}">{t}</p>')

def em(t, dark):
    col = LIGHTBLUE if dark else BLUE
    return f'<span style="font-family:\'Playfair Display\',Georgia,serif; font-style:italic; font-weight:700; color:{col}">{t}</span>'

def iconrow(glyph, bg, title, body, dark, gap=30, tsize=56, bsize=42):
    ink  = INK_ON_D if dark else INK
    mute = MUTE_ON_D if dark else MUTE
    b = (f'<p style="margin:14px 0 0; font-family:\'Inter\',Arial,sans-serif; font-size:{bsize}px; '
         f'font-weight:400; line-height:1.34; color:{mute}">{body}</p>') if body else ""
    return f'''<div style="display:flex; gap:{gap}px; align-items:flex-start; margin:0">
{chipicon(glyph, bg)}
<div style="flex:1"><p style="margin:0; font-family:'Poppins',Arial,sans-serif; font-size:{tsize}px; font-weight:700; line-height:1.14; letter-spacing:-1.2px; color:{ink}">{title}</p>{b}</div>
</div>'''

def statrows(items, dark):
    """Big blue term on the left, plain description on the right, hairline between."""
    line = "rgba(255,255,255,.14)" if dark else "rgba(16,19,28,.12)"
    ink  = INK_ON_D if dark else INK
    mute = MUTE_ON_D if dark else MUTE
    blue = LIGHTBLUE if dark else BLUE
    out = []
    for i, (term, desc) in enumerate(items):
        top = f"border-top:1px solid {line}; " if i else ""
        out.append(f'''<div style="{top}display:flex; gap:38px; align-items:baseline; padding:{30 if i else 0}px 0 30px">
<p style="flex:none; width:300px; margin:0; font-family:'Poppins',Arial,sans-serif; font-size:72px; font-weight:800; letter-spacing:-3px; line-height:1; color:{blue}">{term}</p>
<p style="flex:1; margin:0; font-family:'Inter',Arial,sans-serif; font-size:40px; font-weight:400; line-height:1.32; color:{mute}">{desc}</p>
</div>''')
    return f'<div style="margin:0">{"".join(out)}</div>'

def bigstat(value, label, dark, mt=40):
    """A number and its caption. With no number yet, the caption stands alone
    rather than leaving a stray dash where the figure will go."""
    mute = MUTE_ON_D if dark else MUTE
    blue = LIGHTBLUE if dark else BLUE
    if not value:
        return (f'<p style="margin:{mt}px 0 0; font-family:\'Inter\',Arial,sans-serif; font-size:32px; '
                f'line-height:1.3; color:{mute}">{label}</p>')
    return f"""<div style="display:flex; align-items:baseline; gap:28px; margin-top:{mt}px">
<span style="font-family:'Poppins',Arial,sans-serif; font-size:80px; font-weight:800; letter-spacing:-4px; line-height:1; color:{blue}">{value}</span>
<span style="flex:1; font-family:'Inter',Arial,sans-serif; font-size:34px; line-height:1.3; color:{mute}">{label}</span>
</div>"""


def mascot(src, w, right, bottom, extra=""):
    return (f'<img src="{src}" alt="" aria-hidden="true" style="position:absolute; '
            f'right:{right}px; bottom:{bottom}px; width:{w}px; height:auto; {extra}">')

def slide(path, n, title, series, dark, body, foot_right, art="", lang="en", pad=52):
    bg = DARK_BG if dark else PAPER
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
<div style="width:{W}px; height:{H}px; box-sizing:border-box; padding:78px 88px 76px; background:{bg}; display:flex; flex-direction:column; position:relative; overflow:hidden">
{art}
<div style="position:relative; display:flex; flex-direction:column; height:100%">
{header(series, n, dark)}
<div style="flex:1; display:flex; flex-direction:column; justify-content:center; padding:{pad}px 0">
{body}
</div>
{footer(foot_right, dark)}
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

S = []

# 1 — cover ---------------------------------------------------------------
S.append(slide("Main.dc.html", 1, "I trained an AI to catch diabetic blindness", "Build in Public", False,
  f'''<div style="width:590px">
{eyebrow("Built for HealthaCon 2027", False)}
{head("I trained an AI to catch diabetic blindness.", False, 94, 0.98, -3.2)}
{sub("Then I built the part everyone skips: getting the patient actually treated.", False, 42, 36, 1.34, INK)}
</div>''',
  "Swipe &rarr;",
  mascot(POSE["present"], 364, 28, 136)))

# 2 — the problem ---------------------------------------------------------
S.append(slide("S2.dc.html", 2, "Pakistan is first in the world for diabetes", "The problem", False,
  f'''{eyebrow("The problem", False)}
{head("Pakistan is first in the world for diabetes.", False, 74, 1.02, -2.4)}
<div style="margin-top:40px">{statrows([
  ("34.5M", "adults live with diabetes in Pakistan today. 70.2 million are projected by 2050."),
  ("31.4%", "of adults &mdash; the highest age-standardised rate of any country on earth."),
  ("&gt;70%", "of diabetics in Pakistani clinic studies had never had retinal screening."),
], False)}</div>
{sub("IDF Diabetes Atlas, 11th ed. &middot; Pakistani single-centre studies", False, 26, 10)}''',
  HANDLE))

# 3 — the gap -------------------------------------------------------------
S.append(slide("S3.dc.html", 3, "The algorithm was solved in 2016", "The gap", True,
  f'''{eyebrow("The gap", True)}
{head(f'The algorithm was solved in 2016. The delivery {em("never was.", True)}', True, 86, 1.04, -2.8)}
{sub("Google hit 90.3% sensitivity on this exact task a decade ago, in JAMA. Nothing since has changed that. What nobody has built is the part after the finding &mdash; in a country with roughly 15 ophthalmologists per million people and no national screening programme at all.", True, 42, 44)}
{sub("Gulshan V, et al. JAMA. 2016;316(22):2402&ndash;2410.", True, 26, 34)}''',
  HANDLE))

# 4 — the sensor ----------------------------------------------------------
S.append(slide("S4.dc.html", 4, "A grader small enough to live in a browser tab", "The sensor", False,
  f'''{eyebrow("Layer 1 &mdash; the sensor", False)}
{head("A grader small enough to live in a browser tab.", False, 66, 1.04, -2.2)}
<div style="display:flex; flex-direction:column; gap:30px; margin-top:40px">
{iconrow(cross(30), BLUE, "25,290 real retina photographs", "From the public EyePACS screening set, graded 0&ndash;4 by human readers.", False, 28, 46, 37)}
{iconrow(cross(30), BLUE, "MobileNetV3, 4.2M parameters", "17&nbsp;MB of ONNX. Graded on the device, offline, in under a second.", False, 28, 46, 37)}
{iconrow(cross(30), BLUE, "A second model for the rest of the eye", "Cataract, glaucoma, AMD and hypertensive retinopathy, from ODIR-5K.", False, 28, 46, 37)}
</div>
{bigstat(SENSOR_STAT, SENSOR_LABEL, False)}''',
  HANDLE, pad=20))

# 5 — the rails -----------------------------------------------------------
S.append(slide("S5.dc.html", 5, "It is allowed to say I do not know", "The rails", False,
  f'''{eyebrow("Layer 2 &mdash; the rails", False)}
{head(f'It is allowed to say {em("&ldquo;I don&rsquo;t know.&rdquo;", False)}', False, 72, 1.04, -2.4)}
{sub("Most screening AI returns one grade and a confidence score nobody can check. Nigahban returns the <b style='color:#10131C; font-weight:600'>set</b> of grades it cannot rule out, with a coverage guarantee that holds on data it has never seen.", False, 36, 28)}
<div style="display:flex; flex-direction:column; gap:28px; margin-top:38px">
{iconrow("&#10003;", GREEN, "&#123;0&#125; &mdash; one grade", "Only grade 0 is left. This patient goes home and comes back in a year.", False, 28, 46, 37)}
{iconrow("&times;", RED, "&#123;1, 2, 3&#125; &mdash; three grades", "The model has formally declined to grade this eye. A human reads it.", False, 28, 46, 37)}
</div>
{bigstat(RAILS_STAT, RAILS_LABEL, False)}''',
  HANDLE, pad=20))

# 6 — the agent -----------------------------------------------------------
S.append(slide("S6.dc.html", 6, "A referral slip is not a plan", "The agent", True,
  f'''{eyebrow("Layer 3 &mdash; the agent", True)}
{head("A referral slip is not a plan.", True, 84, 1.02, -3.0)}
{sub("So an agent writes one. It reads the confidence set rather than the grade, searches real Pakistani eye hospitals, and designs around whatever the patient says will actually stop them going.", True, 36, 28)}
<div style="display:flex; flex-direction:column; gap:28px; margin-top:38px">
{iconrow(cross(30), BLUE, "A named clinic, with its real cost", "LRBT, Al-Shifa Trust, SIOVS, Al-Ibrahim &mdash; and it may not invent one.", True, 28, 46, 37)}
{iconrow(cross(30), BLUE, "A script in the patient&rsquo;s language", "Urdu, Sindhi, Punjabi or Pashto, spoken aloud by the phone.", True, 28, 46, 37)}
{iconrow(cross(30), BLUE, "A re-plan when they do not go", "The agent is told the last plan failed and may not repeat it.", True, 28, 46, 37)}
</div>''',
  HANDLE, pad=20))

# 7 — honest limits -------------------------------------------------------
S.append(slide("S7.dc.html", 7, "What it cannot do yet", "Stated plainly", False,
  f'''{eyebrow("Stated plainly", False, RED)}
{head("What it cannot do &mdash; yet.", False, 84, 1.02, -3.0)}
<div style="display:flex; flex-direction:column; gap:28px; margin-top:38px">
{iconrow("&times;", RED, "Trained on American and Chinese eyes", "EyePACS and ODIR. It must be revalidated on Pakistani retinas before any clinical claim, and that is Phase&nbsp;1, not a footnote.", False, 28, 46, 37)}
{iconrow("&times;", RED, "It triages. It does not diagnose.", "Not a registered device. Every amber and red case goes to an ophthalmologist.", False, 28, 46, 37)}
{iconrow("&times;", RED, "It refuses blurred photographs", "Instead of guessing at them, which is the most dangerous thing a screening tool can do.", False, 28, 46, 37)}
</div>
{sub("A model you cannot name the limits of is not one you should trust.", False, 32, 38, 1.3, INK)}''',
  HANDLE, pad=20))

# 8 — close ---------------------------------------------------------------
S.append(slide("S8.dc.html", 8, "We do not count scans. We count the patients who were seen.", "Nigahban", True,
  f'''<div style="width:560px">
{head(f'We do not count scans. We count the patients who were {em("seen.", True)}', True, 74, 1.04, -2.4)}
{sub("Every screen writes to a registry, and it reports one number: <b style='color:#E8ECF6; font-weight:600'>referral completion rate</b>. Not sensitivity. Not scans performed.", True, 40, 36)}
<div style="margin-top:46px">
  <p style="margin:0; font-family:'Noto Nastaliq Urdu',serif; font-size:58px; line-height:1.9; color:{LIGHTBLUE}; direction:rtl; text-align:left">&#1606;&#1711;&#1729;&#1576;&#1575;&#1606;</p>
  <p style="margin:10px 0 0; font-family:'Inter',Arial,sans-serif; font-size:30px; color:{MUTE_ON_D}">Nigahban &mdash; guardian. Built for HealthaCon 2027.</p>
  <p style="margin:12px 0 0; font-family:'Inter',Arial,sans-serif; font-size:29px; font-weight:500; color:{LIGHTBLUE}">uzair-portfolio-murex.vercel.app</p>
</div>
</div>''',
  HANDLE,
  mascot(POSE["wave"], 250, 54, 152)))

# -------------------------------------------------------------------------
titles = ["1 — Cover", "2 — The problem", "3 — The gap", "4 — The sensor",
          "5 — The rails", "6 — The agent", "7 — Honest limits", "8 — Close"]
boards, order = {}, []
for i, (path, html) in enumerate(S):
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
                     "text": "Nigahban — 8-slide carousel (1080 × 1350), Uzair Ahmad brand system",
                     "kind": "title1", "maxW": 8 * (W + 80) - 80}},
    "designSystems": [],
}
(OUT / "canvas.json").write_text(json.dumps(canvas, indent=2))
print("carousel:", len(S), "slides; metrics:", "real" if ev else "pending")
