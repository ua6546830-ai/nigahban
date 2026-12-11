# -*- coding: utf-8 -*-
"""Build carousel 02 — "Ninety seconds at the counter" — as one HTML page of
eight 1080x1350 artboards, rendered to PNG by cards.js.

Written as a generator rather than by hand because the furniture (header,
footer, counter, swipe cue) repeats eight times, and eight hand-kept copies
of the same markup is how a carousel drifts out of alignment.

Every figure on these boards is one that already survived a source check in
the pitch deck. Nothing here is rounded up for a nicer headline.
"""
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "carousel-02.html"
N = 8

FACES = """
@font-face{font-family:'Poppins';font-weight:600;font-display:block;src:url('fonts/poppins-600.woff2') format('woff2')}
@font-face{font-family:'Poppins';font-weight:700;font-display:block;src:url('fonts/poppins-700.woff2') format('woff2')}
@font-face{font-family:'Poppins';font-weight:800;font-display:block;src:url('fonts/poppins-800.woff2') format('woff2')}
@font-face{font-family:'Inter';font-weight:400;font-display:block;src:url('fonts/inter-400.woff2') format('woff2')}
@font-face{font-family:'Inter';font-weight:500;font-display:block;src:url('fonts/inter-500.woff2') format('woff2')}
@font-face{font-family:'Inter';font-weight:600;font-display:block;src:url('fonts/inter-600.woff2') format('woff2')}
@font-face{font-family:'Playfair Display';font-style:italic;font-weight:700;font-display:block;src:url('fonts/playfair-700i.woff2') format('woff2')}
@font-face{font-family:'Noto Nastaliq Urdu';font-weight:400;font-display:block;src:url('fonts/noto-nastaliq-urdu-400.woff2') format('woff2')}
"""

PAGE_CSS = """
body{ background:#15161a; display:flex; flex-direction:column; align-items:center; gap:36px; padding:36px 0; }
.stage.card{ --pad:86px; }
.card-head{ position:absolute; left:var(--pad); right:var(--pad); top:62px;
            display:flex; align-items:center; justify-content:space-between; }
.card-foot{ position:absolute; left:var(--pad); right:var(--pad); bottom:56px;
            display:flex; align-items:baseline; justify-content:space-between;
            font-family:'Inter',sans-serif; font-size:25px; }
.card-body{ position:absolute; left:var(--pad); right:var(--pad); top:188px; }
.stage.card .mascot{ bottom:92px; }
#s1 .mascot{ bottom:150px; }
.swipe{ display:flex; align-items:center; gap:12px; font-family:'Inter',sans-serif;
        font-weight:600; font-size:25px; letter-spacing:2.4px; text-transform:uppercase;
        color:var(--blue-light); }
.light .swipe{ color:var(--blue-deep); }
.c-head{ font-family:'Poppins',sans-serif; font-weight:800; font-size:92px; line-height:.99;
         letter-spacing:-3.6px; }
.c-sub { font-family:'Inter',sans-serif; font-size:42px; line-height:1.34; margin-top:34px; }
.c-eye { font-family:'Poppins',sans-serif; font-weight:600; font-size:30px; letter-spacing:-.1px; }
.srow  { display:flex; gap:36px; align-items:baseline; padding:23px 0; }
.srow + .srow{ border-top:1px solid rgba(255,255,255,.13); }
.light .srow + .srow{ border-top:1px solid rgba(16,19,28,.12); }
.srow .term{ flex:none; width:300px; font-family:'Poppins',sans-serif; font-weight:800;
             font-size:72px; letter-spacing:-3px; line-height:1; }
.srow .desc{ flex:1; font-family:'Inter',sans-serif; font-size:38px; line-height:1.3; }
.bullets{ display:flex; flex-direction:column; gap:30px; margin-top:44px; }
.bullet{ display:flex; gap:28px; align-items:flex-start; }
.bullet .ico{ flex:none; width:64px; height:64px; border-radius:18px; background:var(--blue);
              color:#fff; display:flex; align-items:center; justify-content:center;
              font-family:'Poppins',sans-serif; font-weight:700; font-size:30px; }
.bullet .bt{ font-family:'Poppins',sans-serif; font-weight:700; font-size:46px; line-height:1.14;
             letter-spacing:-1.3px; }
.bullet .bb{ font-family:'Inter',sans-serif; font-size:36px; line-height:1.33; margin-top:12px; }
"""

CROSS = ('<svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true">'
         '<path d="M10.2 3h3.6v7.2H21v3.6h-7.2V21h-3.6v-7.2H3v-3.6h7.2z" fill="#fff"/></svg>')
ARROW = ('<svg width="30" height="30" viewBox="0 0 24 24" aria-hidden="true">'
         '<path d="M5 12h13M12.5 6l6 6-6 6" fill="none" stroke="currentColor" '
         'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def muted(dark):
    return "var(--on-dark-soft)" if dark else "var(--ink-soft)"


def board(idx, dark, body, swipe=True, mascot=None, bg=None, foot=True):
    cls = "dark" if dark else "light"
    style = f' style="background:{bg}"' if bg else ""
    m = ""
    if mascot:
        pose, side, h = mascot
        m = (f'<div class="mascot" style="{side}; height:{h}px; z-index:2">'
             f'<img src="mascot/{pose}.webp" alt=""></div>')
    right = (f'<span class="swipe">swipe {ARROW}</span>') if swipe else "@dr.uzair.m.ahmad"
    ft = (f'<div class="card-foot" style="color:{muted(dark)}">'
          f'<span>Dr Uzair Ahmad, R.Ph.</span>{right}</div>') if foot else ""
    return f'''<section class="stage card {cls}" id="s{idx}"{style}>
  <div class="card-head">
    <span class="chip" style="color:{'var(--on-dark)' if dark else 'var(--ink)'}">
      <span class="mark">{CROSS}</span>NIGAHBAN
    </span>
    <span class="counter">{idx}/{N}</span>
  </div>
  {m}
  <div class="card-body">
{body}
  </div>
  {ft}
</section>'''


def srows(items, dark):
    out = []
    for term, desc in items:
        out.append(f'<div class="srow"><p class="term accent">{term}</p>'
                   f'<p class="desc" style="color:{muted(dark)}">{desc}</p></div>')
    return "<div>" + "".join(out) + "</div>"


def bullets(items, dark):
    out = []
    for n, title, body in items:
        out.append(f'<div class="bullet"><span class="ico">{n}</span><div>'
                   f'<p class="bt">{title}</p>'
                   f'<p class="bb" style="color:{muted(dark)}">{body}</p></div></div>')
    return '<div class="bullets">' + "".join(out) + "</div>"


# ---- the eight boards ----------------------------------------------------
B = []

# 1 — cover
B.append(board(1, True, f'''
    <p class="c-eye accent">A PHARMACY COUNTER · KARACHI</p>
    <h1 class="c-head" style="margin-top:28px; max-width:860px">Ninety seconds<br>at the <span class="em accent">counter</span>.</h1>
    <p class="c-sub" style="color:{muted(True)}; max-width:600px">How a routine medicine refill becomes an eye screening &mdash; offline, on a phone the pharmacist already owns.</p>
''', mascot=("present", "right:-26px", 640)))

# 2 — the denominator
B.append(board(2, False, f'''
    <p class="c-eye accent">THE DENOMINATOR</p>
    <h1 class="c-head" style="margin-top:26px; max-width:880px">One adult in three.</h1>
    <div style="margin-top:46px">{srows([
        ("34.5M", "adults in Pakistan living with diabetes &mdash; the highest age-standardised rate on earth, 31.4%."),
        ("&gt;70%", "of people with diabetes in Pakistani clinic studies had never had a retinal exam."),
        ("15", "ophthalmologists per million people. About 3,500 in the whole country."),
    ], False)}</div>
    <p style="margin-top:38px; font-family:'Inter',sans-serif; font-size:25px; line-height:1.4; color:{muted(False)}; max-width:760px">
      IDF Diabetes Atlas 11th ed. 2025 &middot; PMC-indexed screening-gap studies &middot; SEVA Pakistan.</p>
'''))

# 3 — why the counter
B.append(board(3, True, f'''
    <p class="c-eye accent">THE DISTRIBUTION INSIGHT</p>
    <h1 class="c-head" style="margin-top:26px; max-width:900px; font-size:82px; letter-spacing:-3px">She sees a pharmacist monthly and an eye doctor <span class="em accent">never</span>.</h1>
    <div style="margin-top:44px">{srows([
        ("80k", "pharmacies and medicine outlets nationwide, against about 3,500 ophthalmologists."),
        ("12 ×", "times a year somebody on diabetes medicine collects a refill."),
    ], True)}</div>
    <p class="c-sub" style="color:{muted(True)}; max-width:820px; margin-top:26px; font-size:34px">
      Screening does not need a new appointment. It needs to ride one that already happens.</p>
'''))

# 4 — step one
B.append(board(4, False, f'''
    <p class="c-eye accent">STEP ONE &middot; 20 SECONDS</p>
    <h1 class="c-head" style="margin-top:26px; max-width:880px">The photograph.</h1>
    {bullets([
        ("1", "A clip-on lens, not a fundus camera",
         "A condensing lens held over the pharmacy phone. No fundus camera, no darkroom, no technician."),
        ("2", "The app refuses a bad photograph",
         "Focus, exposure and how much of the frame the retina fills are all checked before anything is graded."),
        ("3", "Refusing to grade is a feature",
         "An unreadable image returns &ldquo;retake&rdquo;, not a guess. That is what a clinician would do."),
    ], False)}
'''))

# 5 — step two
B.append(board(5, True, f'''
    <p class="c-eye accent">STEP TWO &middot; ONE SECOND</p>
    <h1 class="c-head" style="margin-top:24px; max-width:880px; font-size:84px; letter-spacing:-3.2px">Graded with the internet <span class="em accent">off</span>.</h1>
    <div style="margin-top:44px">{srows([
        ("17 MB", "the whole model, cached once &mdash; it runs in load-shedding and in dead zones."),
        ("0.47s", "to crop, grade and draw the attention map, on four phone cores."),
        ("90%", "conformal coverage: the <b style='color:var(--on-dark)'>set</b> of grades it returns holds the truth at a stated rate."),
    ], True)}</div>
    <p class="c-sub" style="color:{muted(True)}; max-width:940px; margin-top:20px; font-size:33px">
      One grade in the set resolves at the counter; more than one goes to a specialist.</p>
'''))

# 6 — step three
B.append(board(6, False, f'''
    <p class="c-eye accent">STEP THREE &middot; THE PART EVERYBODY SKIPS</p>
    <h1 class="c-head" style="margin-top:26px; max-width:880px">Not a slip of paper. A plan.</h1>
    <div style="margin-top:46px">
      <div class="refcard" style="box-shadow:0 30px 70px rgba(10,13,21,.16)">
        <div class="row"><span class="lab">Urgency</span><span class="val" style="color:#C2322C">Red &middot; within 2 weeks</span></div>
        <div class="row"><span class="lab">Clinic</span><span class="val">Named, 4.2 km away</span></div>
        <div class="row"><span class="lab">What it costs</span><span class="val">Rs 1,800 first visit</span></div>
        <div class="row"><span class="lab">Letter</span><span class="val">Urdu &amp; English</span></div>
        <div class="row"><span class="lab">Follow-up</span><span class="val">Pharmacist calls on day 10</span></div>
      </div>
    </div>
    <p class="c-sub" style="color:{muted(False)}; max-width:880px; margin-top:34px; font-size:38px">
      An agent writes this at the counter, in front of the patient, while they are still standing there.</p>
'''))

# 7 — the metric
B.append(board(7, True, f'''
    <p class="c-eye accent">THE NUMBER THAT DECIDES IT</p>
    <h1 class="c-head" style="margin-top:26px; max-width:920px">Not accuracy. Referral completion rate.</h1>
    <p class="c-sub" style="color:{muted(True)}; max-width:900px">
      Research on AI-enabled retinopathy screening in South Asia reports referral adherence as suboptimal &mdash; knowledge,
      logistics and health-system friction, not missed diagnoses. <b class="on">No Pakistani figure has ever been published.</b>
    </p>
    <p class="c-sub" style="color:{muted(True)}; max-width:900px; margin-top:30px">
      We intend to publish the first one, and then to beat it &mdash; measured against a paper referral slip, randomised.
    </p>
'''))

# 8 — close
B.append(board(8, True, f'''
    <p class="c-eye accent" style="text-align:center">HEALTHACON 2027 &middot; PHARMEVO &times; ICCBS</p>
    <h1 class="c-head" style="text-align:center; margin-top:34px; font-size:120px; color:var(--blue-light)">Nigahban</h1>
    <p class="ur on" style="text-align:center; font-size:76px; margin-top:6px">نگہبان</p>
    <p class="c-sub" style="text-align:center; color:{muted(True)}; font-size:44px; margin-top:12px">guardian</p>
    <p class="c-sub" style="text-align:center; color:{muted(True)}; font-size:34px; margin-top:46px; max-width:820px; margin-left:auto; margin-right:auto">
      Built solo by a final-year Pharm.D in Karachi.<br>Save this if you work anywhere near diabetes care.</p>
''', swipe=False, foot=False, mascot=("wave", "left:-30px", 520)))


def main():
    doc = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Nigahban — carousel 02 — Ninety seconds at the counter</title>
<style>{FACES}</style>
<link rel="stylesheet" href="ds.css">
<style>{PAGE_CSS}</style>
</head><body>
{chr(10).join(B)}
</body></html>
'''
    OUT.write_text(doc, encoding="utf-8")
    print(f"wrote {OUT} — {N} artboards")


if __name__ == "__main__":
    main()
