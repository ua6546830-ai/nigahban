"""Builds nigahban-financial-model.xlsx. Three live scenarios, no pasted results.

    python docs/pitch/model.py && python <xlsx skill>/scripts/recalc.py docs/pitch/nigahban-financial-model.xlsx
"""
import json
import pathlib
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from copy import copy
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.text import RichText
from openpyxl.drawing.line import LineProperties
from openpyxl.drawing.text import CharacterProperties, Font as TF, Paragraph, ParagraphProperties
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

HERE = pathlib.Path(__file__).resolve().parent
PT = json.loads((HERE.parent.parent / "reports" / "patients.json").read_text())["patients_both_eyes"]

F = "Arial"
INK, BLUE, MUTE, PALE, LINE = "0B0D14", "2F5BF0", "4D5468", "EEF2FF", "D5D6D3"
PKR, PCT, NUM, NUM1 = '#,##0;(#,##0);"-"', '0.0%;(0.0%);"-"', '#,##0;(#,##0);"-"', '#,##0.0;(#,##0.0);"-"'
thin = Side(style="thin", color=LINE)
wb = Workbook()


def put(ws, ref, v, fmt=None, bold=False, color=INK, size=10, fill=None, wrap=False, h=None, it=False):
    c = ws[ref]
    c.value = v
    c.font = Font(name=F, size=size, bold=bold, color=color, italic=it)
    ind = 1 if color == MUTE and wrap else 0
    if fmt: c.number_format = fmt
    if fill: c.fill = PatternFill("solid", fgColor=fill)
    c.alignment = Alignment(wrap_text=wrap, vertical="center", horizontal=h or ("left" if ind else None), indent=ind)
    return c


def sheet(name, widths, title, sub):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    for i, w in enumerate(widths, 1): ws.column_dimensions[L(i)].width = w
    put(ws, "A1", title, bold=True, size=16)
    put(ws, "A2", sub, color=MUTE)
    ws.row_dimensions[1].height = 26
    return ws


def head(ws, r, vals, c0=1):
    for i, v in enumerate(vals):
        put(ws, f"{L(c0+i)}{r}", v, bold=True, color="FFFFFF", fill=INK, h="left" if i == 0 and c0 == 1 else "center", wrap=True)


# ------------------------------------------------------------ assumptions
A = sheet("Assumptions", [76, 14, 13, 13, 13, 92], "Assumptions",
          "Change only the blue numbers. Yellow cells matter most and should be replaced with quotes or pilot data first. All money is in Pakistani rupees (PKR).")
head(A, 4, ["Input", "Unit", "Cautious", "Base", "Strong", "Where it comes from"])
R = {}
r = 5


def sec(t):
    global r
    put(A, f"A{r}", t, bold=True, color=BLUE, size=11)
    r += 1


def inp(k, label, unit, vals, src, fmt=NUM, key=False, link=False):
    global r
    if not isinstance(vals, tuple): vals = (vals,) * 3
    put(A, f"A{r}", label); put(A, f"B{r}", unit, color=MUTE)
    for c, v in zip("CDE", vals):
        put(A, f"{c}{r}", v, fmt, color="0000FF", fill="FFFF00" if key else None, h="right")
    put(A, f"F{r}", src, color=MUTE, wrap=True)
    if len(src) > 95: A.row_dimensions[r].height = 27
    for c in "ABCDEF": A[f"{c}{r}"].border = Border(bottom=thin)
    R[k] = r
    r += 1


def a(k, sc="Base"): return f"Assumptions!${dict(Cautious='C', Base='D', Strong='E')[sc]}${R[k]}"


sec("Timing and counters")
inp("pilot_q", "Pilot starts in quarter", "quarter no.", 3, "Roadmap: Phase 1 is months 0 to 6, Phase 2 is months 6 to 12.")
inp("pilot_n", "Pilot counters", "counters", 50, "Roadmap: 50 pharmacy counters in Karachi.")
inp("pilot_ramp", "Pilot counters live by the end of the first pilot quarter", "share", .5, "Planning assumption.", PCT)
inp("reg_q", "First quarter of patient-paid screens and new counters, after DRAP registration", "quarter no.", (10, 8, 7), "Roadmap puts registration within months 12 to 24. DRAP timing is not ours to set. No expansion is modelled before it.", key=True)
inp("add0", "New counters in that first quarter", "counters", (30, 60, 100), "Planning assumption.", key=True)
inp("addg", "Growth in new counters, each quarter after", "% a quarter", (.15, .25, .30), "Planning assumption.", PCT)
sec("Volume")
inp("ppd", "Patients screened per counter per working day", "patients", (.75, 1.5, 2.5), "The most important unknown. The pilot measures it. See the reality check on the Market sheet.", '0.00', key=True)
inp("days", "Working days a quarter", "days", 75, "25 a month.")
inp("unread", "Patients whose photo stays unreadable after a retake (not charged, referred anyway)", "share", (.20, .12, .08), "Planning assumption. A phone lens is harder to use than a clinic camera. Phase 1 measures it.", PCT)
inp("home", "Patients sent home", "share", PT["home"]["share"], "Measured: 719 EyePACS patients with both eyes checked, reports/patients.json. US patients; Pakistani results may differ.", PCT)
inp("read", "Patients whose photos a doctor reads remotely", "share", PT["photo_read_by_doctor"]["share"], "Measured, same file: more than one grade possible, but none above grade 1.", PCT)
inp("refer", "Patients referred in person", "share", PT["referred_in_person"]["share"], "Measured, same file: worst possible grade is 2 or more.", PCT)
sec("Price and revenue")
inp("p_sp", "Sponsored price per screen", "PKR", (200, 250, 300), "Deck range PKR 200 to 300, a planning price. No sponsor has agreed to it.", key=True)
inp("p_pt", "Patient-paid price per screen", "PKR", (200, 250, 300), "Deck range PKR 200 to 300, against PKR 2,000 to 5,000 for a private retinal exam. To be tested in the pilot.", key=True)
inp("sp_pre", "Screens paid by a sponsor before registration", "share", (0, 1, 1), "Base and Strong assume a patient-support programme pays for pilot screens. Cautious assumes nobody does.", PCT, key=True)
inp("sp_post", "Screens paid by a sponsor after registration (patients pay for the rest)", "share", (.6, .5, .4), "Planning assumption.", PCT)
inp("reg_rev", "National registry revenue a year", "PKR", 0, "Left at zero. It depends on consent, law and a buyer that do not exist yet.")
sec("Cost of each screen")
inp("share", "Pharmacy share of the price", "share", (.35, .30, .25), "Planning assumption. The counter needs a reason to offer it.", PCT, key=True)
inp("readfee", "Doctor's fee to read one patient's photos remotely", "PKR", (150, 100, 80), "Planning assumption. No Pakistani figure found. Agree it with the clinical co-founder.", key=True)
inp("follow", "Calls and SMS for each patient sent to a doctor", "PKR", (40, 30, 25), "Planning assumption: a reminder and one or two phone calls.")
inp("wear", "Consumables and lens wear per screen", "PKR", (15, 10, 8), "Planning assumption.")
inp("fee", "Mobile-wallet or card fee on patient payments", "share", .02, "Planning assumption.", PCT)
inp("tax", "Minimum tax on turnover", "share", .0125, "Planning assumption. Confirm with an accountant, including any startup exemption.", PCT)
sec("Setting up a counter")
inp("kit", "Lens, phone mount and spares, per counter", "PKR", (138000, 41000, 28000), "Published figures: about US$400 for a 20D lens and app, under US$100 for an adapter. Cautious is US$500, Base US$150, Strong US$100, at PKR 276 per US$. The pharmacy uses its own phone. Get a quote.", key=True)
inp("kitpay", "Kits for new counters paid by a sponsor or the pharmacy, after registration", "share", 0, "Zero in every case. Set it to 100% to see what a sponsor buying the lenses is worth.", PCT)
inp("train", "Training and first visit, per counter", "PKR", (20000, 15000, 12000), "Planning assumption: one day on site, with materials.")
inp("repl", "Kits replaced each quarter", "share", .04, "Planning assumption.", PCT)
sec("Monthly pay in year 1")
S1 = "Benchmarks: starting pharmacist PKR 78,000 to 140,000 a month (WageIndicator); software engineer in Karachi about PKR 89,000 (Indeed)."
inp("w_f", "Founder", "PKR a month", 100000, S1)
inp("w_o", "Ophthalmologist, clinical lead, part-time", "PKR a month", 120000, "Planning assumption for a part-time co-founder. To be negotiated, with equity.", key=True)
inp("w_h", "Hardware engineer, co-founder", "PKR a month", 100000, "Planning assumption, with equity.")
inp("w_r", "Research coordinator", "PKR a month", 80000, "Planning assumption, low end of the pharmacist range.")
inp("w_q", "Quality and regulatory officer, from the pilot", "PKR a month", 90000, "Planning assumption.")
inp("w_s", "Software engineer, from quarter 5", "PKR a month", 120000, "Planning assumption, above the Karachi average for experience.")
inp("w_p", "Partnerships manager, from quarter 5", "PKR a month", 110000, "Planning assumption.")
inp("w_fo", "Field officer, one for every 60 counters from the pilot", "PKR a month", 65000, "Planning assumption.")
inp("cpo", "Counters per field officer", "counters", 60, "Planning assumption.")
inp("onc", "Employer costs on top of pay", "share", .10, "Planning assumption: EOBI, social security, leave.", PCT)
inp("infl", "Yearly rise in pay and running costs", "% a year", .08, "Planning assumption.", PCT)
sec("Studies and registration, one-off")
inp("img", "Pakistani images collected in Phase 1", "images", 5000, "Roadmap: about 5,000 images with ICCBS.")
inp("img_c", "Cost to collect one image at a partner clinic", "PKR", (150, 100, 75), "Planning assumption.")
inp("grd", "Two specialist graders, per image", "PKR", (240, 160, 120), "Planning assumption: PKR 80 per grader per image in Base.", key=True)
inp("cam", "Clinic-camera hire for the phone comparison", "PKR", 300000, "Planning assumption. Zero if ICCBS lends one.")
inp("eth", "Ethics review, consent forms and data protection", "PKR", 150000, "Planning assumption.")
inp("base", "First Pakistani referral-attendance study", "PKR", 200000, "Planning assumption: follow-up calls to referred patients.")
inp("legal", "Company registration, contracts and trademark", "PKR", 200000, "Planning assumption.")
inp("trial", "Randomised pilot: statistician, monitoring, data and insurance", "PKR", (1500000, 1200000, 1000000), "Planning assumption, spread over the two pilot quarters.", key=True)
inp("drap_fee", "DRAP device registration fee, local manufacture", "PKR", 26100, "DRAP fee notice, 1 August 2025, Class B to D, read from a poor scan. A newer notice may apply: confirm with DRAP. Establishment licence fee not found.")
inp("qms", "Quality system, technical file and safety testing", "PKR", (4000000, 2500000, 2000000), "Planning assumption, spread over three quarters from quarter 5. Get a consultant's quote.", key=True)
sec("Running costs")
inp("office", "Office, tools, internet and accounts", "PKR a month", 60000, "Planning assumption. Assumes ICCBS incubation space, so no rent.")
inp("travel", "Travel and field costs", "PKR a month", 40000, "Planning assumption.")
inp("ins", "Professional indemnity insurance, after registration", "PKR a month", 40000, "Planning assumption.")
inp("ai", "Language-model planning, when online", "PKR a month", 15000, "Planning assumption. Offline planning costs nothing.")
sec("Funding and impact")
inp("cont", "Contingency added to every funding round", "share", .10, "Planning assumption.", PCT)
inp("prev", "Patients screened who have referable disease", "share", PT["referable_prevalence"], "Measured in the same 719 patients. Pakistani pooled studies: 28.8% have any retinopathy (Mumtaz 2018).", PCT)
inp("sens", "Of those, sent to a doctor by the counter rule", "share", PT["referable_sent"]["share"], "Measured: 164 of 172 patients.", PCT)
inp("att0", "Referred patients who attend with a paper slip", "share", .145, "Chauhan et al., JMIR Form Res 2025;9:e67047: 23 of 159, Indian Punjab, older adults during COVID-19. No Pakistani figure exists.", PCT)
inp("att1", "Referred patients who attend with follow-up", "share", (.145, .25, .35), "A target, not a result. The randomised pilot tests it. Cautious assumes no gain.", PCT, key=True)
A.freeze_panes = "C5"

# ------------------------------------------------------------ quarterly model
Q = [L(c) for c in range(3, 15)]       # C..N
YR = {"O": (0, 3), "P": (4, 7), "Q": (8, 11)}
ROW = {}


def model(sc):
    ws = sheet(sc, [54, 11] + [11.5] * 12 + [13.5] * 3, f"{sc} case: 12 quarters",
               "Every cell is a formula fed by the Assumptions sheet. PKR unless stated. Negative numbers are in brackets.")
    x = lambda k: a(k, sc)
    head(ws, 4, ["", "Unit"] + [f"Q{i}" for i in range(1, 13)] + ["Year 1", "Year 2", "Year 3"])
    put(ws, "A5", "Phase", color=MUTE)
    for i, c in enumerate(Q):
        put(ws, f"{c}5", "Validate" if i < 2 else "Pilot" if i < 4 else "Scale", color=MUTE, h="right", size=8)
        put(ws, f"{c}6", i + 1, "0", color=MUTE, h="right")
        put(ws, f"{c}7", f"=(1+{x('infl')})^INT(({c}6-1)/4)", "0.00", color="008000", h="right")
    put(ws, "A6", "Quarter number", color=MUTE); put(ws, "A7", "Cost index", color=MUTE)
    row = [8]

    def s(t):
        row[0] += 1
        put(ws, f"A{row[0]}", t, bold=True, color=BLUE, size=11); row[0] += 1

    def line(k, label, unit, fn, yr="sum", fmt=PKR, total=False, green=False):
        n = row[0]; ROW[k] = n
        put(ws, f"A{n}", label, bold=total); put(ws, f"B{n}", unit, color=MUTE)
        for i, c in enumerate(Q):
            put(ws, f"{c}{n}", fn(c, Q[i - 1] if i else None, n), fmt, bold=total, h="right")
        for c, (i, j) in YR.items():
            rng = f"{Q[i]}{n}:{Q[j]}{n}"
            put(ws, f"{c}{n}", f"=SUM({rng})" if yr == "sum" else f"={Q[j]}{n}" if yr == "last" else f"=MIN({rng})", fmt, bold=True, h="right", fill=PALE)
        if total:
            for c in ["A", "B"] + Q + list(YR): ws[f"{c}{n}"].border = Border(top=Side(style="thin", color=INK))
        row[0] += 1

    g = lambda k, c: f"{c}{ROW[k]}"
    s("Counters and patients")
    line("newc", "New counters", "counters", lambda c, p, n: f"=IF({c}$6={x('pilot_q')},ROUND({x('pilot_n')}*{x('pilot_ramp')},0),IF({c}$6={x('pilot_q')}+1,{x('pilot_n')}-ROUND({x('pilot_n')}*{x('pilot_ramp')},0),0))+IF({c}$6>={x('reg_q')},ROUND({x('add0')}*(1+{x('addg')})^({c}$6-{x('reg_q')}),0),0)", fmt=NUM)
    line("cnt", "Counters live, end of quarter", "counters", lambda c, p, n: f"={c}{n-1}" + (f"+{p}{n}" if p else ""), "last", NUM, True)
    line("avg", "Counters live, average", "counters", lambda c, p, n: f"=({g('cnt',c)}+{g('cnt',p) if p else 0})/2", "last", NUM1)
    line("pat", "Patients screened", "patients", lambda c, p, n: f"=ROUND({g('avg',c)}*{x('ppd')}*{x('days')},0)", fmt=NUM)
    line("bill", "Of those, with a readable photo (charged)", "patients", lambda c, p, n: f"=ROUND({g('pat',c)}*(1-{x('unread')}),0)", fmt=NUM)
    line("spn", "Charged to a sponsor", "patients", lambda c, p, n: f"=ROUND({g('bill',c)}*IF({c}$6<{x('reg_q')},{x('sp_pre')},{x('sp_post')}),0)", fmt=NUM)
    line("ptn", "Charged to the patient", "patients", lambda c, p, n: f"=IF({c}$6<{x('reg_q')},0,{g('bill',c)}-{g('spn',c)})", fmt=NUM)
    s("Revenue")
    line("r1", "Sponsored screens", "PKR", lambda c, p, n: f"={g('spn',c)}*{x('p_sp')}")
    line("r2", "Patient-paid screens", "PKR", lambda c, p, n: f"={g('ptn',c)}*{x('p_pt')}")
    line("r3", "National registry", "PKR", lambda c, p, n: f"=IF({c}$6>={x('reg_q')},{x('reg_rev')}/4,0)")
    line("rev", "Revenue", "PKR", lambda c, p, n: f"=SUM({c}{n-3}:{c}{n-1})", total=True)
    s("Cost of the screens")
    line("d1", "Pharmacy share", "PKR", lambda c, p, n: f"=-({g('r1',c)}+{g('r2',c)})*{x('share')}")
    line("d2", "Doctors reading photos", "PKR", lambda c, p, n: f"=-{g('bill',c)}*{x('read')}*{x('readfee')}*{c}$7")
    line("d3", "Follow-up calls and SMS", "PKR", lambda c, p, n: f"=-({g('bill',c)}*({x('read')}+{x('refer')})+({g('pat',c)}-{g('bill',c)}))*{x('follow')}*{c}$7")
    line("d4", "Consumables and lens wear", "PKR", lambda c, p, n: f"=-{g('pat',c)}*{x('wear')}*{c}$7")
    line("d5", "Payment fees and turnover tax", "PKR", lambda c, p, n: f"=-{g('r2',c)}*{x('fee')}-{g('rev',c)}*{x('tax')}")
    line("cm", "Left after the cost of the screens", "PKR", lambda c, p, n: f"={g('rev',c)}+SUM({c}{n-5}:{c}{n-1})", total=True)
    s("People and running costs")
    def pay(k, frm): return lambda c, p, n: f"=IF({c}$6>={frm},-3*{x(k)}*(1+{x('onc')})*{c}$7,0)"
    line("e1", "Founder and co-founders", "PKR", lambda c, p, n: f"=-3*({x('w_f')}+{x('w_o')}+{x('w_h')})*(1+{x('onc')})*{c}$7")
    line("e2", "Research coordinator", "PKR", pay("w_r", 1))
    line("e3", "Quality and regulatory officer", "PKR", pay("w_q", x("pilot_q")))
    line("e4", "Software engineer", "PKR", pay("w_s", 5))
    line("e5", "Partnerships manager", "PKR", pay("w_p", 5))
    line("e6", "Field officers", "PKR", lambda c, p, n: f"=-3*ROUNDUP({g('cnt',c)}/{x('cpo')},0)*{x('w_fo')}*(1+{x('onc')})*{c}$7")
    line("e7", "Office, travel, insurance and tools", "PKR", lambda c, p, n: f"=-3*({x('office')}+{x('travel')}+{x('ai')}+IF({c}$6>={x('reg_q')},{x('ins')},0))*{c}$7")
    line("ovh", "People and running costs", "PKR", lambda c, p, n: f"=SUM({c}{n-7}:{c}{n-1})", total=True)
    s("Kits, studies and registration")
    line("k1", "Lens kits and training for new counters", "PKR", lambda c, p, n: f"=-IF({c}$6={x('pilot_q')}-1,{x('pilot_n')}*{x('kit')},0)-IF({c}$6>={x('reg_q')},{g('newc',c)}*{x('kit')}*(1-{x('kitpay')}),0)-{g('newc',c)}*{x('train')}")
    line("k2", "Replacement kits", "PKR", lambda c, p, n: "=" + (f"-{g('cnt',p)}*{x('repl')}*{x('kit')}" if p else "0"))
    line("k3", "Phase 1 study with Pakistani images", "PKR", lambda c, p, n: f"=IF({c}$6<{x('pilot_q')},-({x('img')}*({x('img_c')}+{x('grd')})+{x('cam')}+{x('eth')}+{x('base')}+{x('legal')})/({x('pilot_q')}-1),0)")
    line("k4", "Randomised pilot", "PKR", lambda c, p, n: f"=IF(AND({c}$6>={x('pilot_q')},{c}$6<={x('pilot_q')}+1),-{x('trial')}/2,0)")
    line("k5", "DRAP registration and quality system", "PKR", lambda c, p, n: f"=IF(AND({c}$6>=5,{c}$6<=7),-({x('qms')}+{x('drap_fee')})/3,0)")
    line("inv", "Kits, studies and registration", "PKR", lambda c, p, n: f"=SUM({c}{n-5}:{c}{n-1})", total=True)
    s("Cash")
    line("op", "Operating result, before kits and studies", "PKR", lambda c, p, n: f"={g('cm',c)}+{g('ovh',c)}", total=True)
    line("ok", "Screens cover the team (1 = yes)", "", lambda c, p, n: f"=IF({g('op',c)}>=0,1,0)", "last", "0")
    line("net", "Net cash flow, before funding", "PKR", lambda c, p, n: f"={g('op',c)}+{g('inv',c)}", total=True)
    line("cum", "Running total, before funding", "PKR", lambda c, p, n: f"={g('net',c)}" + (f"+{p}{n}" if p else ""), "last")
    fr = row[0]
    def fund(c, p, n):
        i = Q.index(c)
        if i not in (0, 2, 4): return "=0"
        end = {0: "D", 2: "F", 4: "N"}[i]
        prev = {0: "0", 2: f"C{n}", 4: f"(C{n}+E{n})"}[i]
        return f"=ROUNDUP(MAX(0,-MIN($C{ROW['cum']}:${end}{ROW['cum']})*(1+{x('cont')})-{prev})/100000,0)*100000"
    line("fund", "Funding needed, paid at the start of each phase", "PKR", fund)
    line("cash", "Cash in hand, end of quarter, if funded", "PKR", lambda c, p, n: f"={g('net',c)}+{g('fund',c)}" + (f"+{p}{n}" if p else ""), "last", total=True)
    s("What it does for patients")
    line("i1", "Patients with referable disease sent to a doctor", "patients", lambda c, p, n: f"={g('bill',c)}*{x('prev')}*{x('sens')}", fmt=NUM)
    line("i2", "Of those, who would attend with a paper slip", "patients", lambda c, p, n: f"={g('i1',c)}*{x('att0')}", fmt=NUM)
    line("i3", "Of those, who attend if the follow-up target is met", "patients", lambda c, p, n: f"={g('i1',c)}*{x('att1')}", fmt=NUM)
    ws.freeze_panes = "C5"
    ws.conditional_formatting.add(f"C9:Q{row[0]}", FormulaRule(formula=["AND(ISNUMBER(C9),C9<0)"], font=Font(name=F, color="B42318")))
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


SC = ["Cautious", "Base", "Strong"]
for sc in SC: model(sc)

# ------------------------------------------------------------ one screen
U = sheet("One screen", [56, 14, 14, 14, 60], "What one screen earns, and what one counter pays back",
          "Year 1 prices. A screen is one patient with both eyes checked and a readable photo, after registration.")
head(U, 4, ["PKR per charged screen"] + SC + ["How it is worked out"])
u = {}
def ul(k, label, fn, note="", fmt=PKR, total=False):
    n = 5 + len(u); u[k] = n
    put(U, f"A{n}", label, bold=total)
    for c, sc in zip("BCD", SC):
        put(U, f"{c}{n}", fn(lambda z: a(z, sc), lambda z: f"{c}{u[z]}", c), fmt, bold=total, h="right", color=INK)
        if total: U[f"{c}{n}"].border = Border(top=Side(style="thin", color=INK))
    put(U, f"E{n}", note, color=MUTE, wrap=True)
ul("price", "Average price", lambda x, y, c: f"={x('sp_post')}*{x('p_sp')}+(1-{x('sp_post')})*{x('p_pt')}", "Sponsored and patient-paid, mixed")
ul("sh", "Pharmacy share", lambda x, y, c: f"=-{y('price')}*{x('share')}")
ul("rd", "Doctor reading photos", lambda x, y, c: f"=-{x('read')}*{x('readfee')}", "Spread over every patient; about 3 in 10 need it")
ul("fu", "Follow-up calls", lambda x, y, c: f"=-({x('read')}+{x('refer')}+{x('unread')}/(1-{x('unread')}))*{x('follow')}", "Includes patients with unreadable photos, who are referred but not charged")
ul("we", "Consumables and wear", lambda x, y, c: f"=-{x('wear')}/(1-{x('unread')})")
ul("ft", "Payment fee and turnover tax", lambda x, y, c: f"=-(1-{x('sp_post')})*{x('p_pt')}*{x('fee')}-{y('price')}*{x('tax')}")
ul("left", "Left for Nigahban", lambda x, y, c: f"=SUM({c}{u['price']}:{c}{u['ft']})", "Pays for the team, then the kits", total=True)
ul("mar", "Share of the price", lambda x, y, c: f"=IF({y('price')}=0,0,{y('left')}/{y('price')})", fmt=PCT)
ul("scr", "Charged screens per counter a quarter", lambda x, y, c: f"={x('ppd')}*{x('days')}*(1-{x('unread')})", fmt=NUM1)
ul("cq", "Left per counter a quarter", lambda x, y, c: f"={y('left')}*{y('scr')}", total=True)
ul("setup", "Cost to set up a counter", lambda x, y, c: f"={x('kit')}+{x('train')}", "Lens kit and training")
ul("pay", "Months for a counter to pay back its set-up", lambda x, y, c: f"=IF({y('cq')}<=0,\"never\",{y('setup')}/{y('cq')}*3)", "Before the field officer and the team", NUM1)
ul("fo", "Field officer cost per counter a quarter", lambda x, y, c: f"=3*{x('w_fo')}*(1+{x('onc')})/{x('cpo')}")
ul("fix", "Fixed team and running costs a quarter, year 3", lambda x, y, c: f"=3*({x('w_f')}+{x('w_o')}+{x('w_h')}+{x('w_r')}+{x('w_q')}+{x('w_s')}+{x('w_p')})*(1+{x('onc')})*(1+{x('infl')})^2+3*({x('office')}+{x('travel')}+{x('ai')}+{x('ins')})*(1+{x('infl')})^2", "Everything except field officers")
ul("be", "Counters needed to cover the team", lambda x, y, c: f"=IF({y('cq')}-{y('fo')}<=0,\"not reached\",ROUNDUP({y('fix')}/({y('cq')}-{y('fo')}),0))", "Before replacing kits or adding counters", NUM, True)
n0 = 5 + len(u) + 2
put(U, f"A{n0}", "Counters needed to cover the team, by price and patients a day (Base case, everything else unchanged)", bold=True, color=BLUE, size=11)
head(U, n0 + 1, ["Price per screen, PKR  \\  patients per counter a day", 1, 1.5, 2, 3])
U[f"E{n0+1}"].alignment = Alignment(horizontal="center")
for i, pr in enumerate([200, 250, 300, 400, 500]):
    n = n0 + 2 + i
    put(U, f"A{n}", pr, PKR, color="0000FF", h="left")
    for c in "BCDE":
        x = lambda z: a(z, "Base")
        left = f"($A{n}*(1-{x('share')}-(1-{x('sp_post')})*{x('fee')}-{x('tax')})+$C${u['rd']}+$C${u['fu']}+$C${u['we']})"
        cq = f"({left}*{c}${n0+1}*{x('days')}*(1-{x('unread')})-$C${u['fo']})"
        put(U, f"{c}{n}", f"=IF({cq}<=0,\"not reached\",ROUNDUP($C${u['fix']}/{cq},0))", NUM, h="right" if c != "E" else "center")
for c in "BCDE": U[f"{c}{n0+1}"].font = Font(name=F, size=10, bold=True, color="FFFFFF")

# ------------------------------------------------------------ market
M = sheet("Market", [66, 18, 80], "Market, and a reality check on volume", "The ceiling is every adult with diabetes screened once a year. It is not a forecast.")
head(M, 4, ["", "Value", "Source"])
m = {}
def ml(k, label, v, src, fmt=NUM, inputv=True, bold=False):
    n = 5 + len(m); m[k] = n
    put(M, f"A{n}", label, bold=bold); put(M, f"B{n}", v, fmt, color="0000FF" if inputv else INK, bold=bold, h="right"); put(M, f"C{n}", src, color=MUTE, wrap=True)
    for c in "ABC": M[f"{c}{n}"].border = Border(bottom=thin)
B = lambda k: f"B{m[k]}"
ml("dm", "Adults with diabetes in Pakistan", 34500000, "IDF Diabetes Atlas, 11th edition, 2025")
ml("und", "Share not yet diagnosed", .269, "IDF Diabetes Atlas, 11th edition, 2025", PCT)
ml("dx", "Adults with diagnosed diabetes", f"={B('dm')}*(1-{B('und')})", "Worked out", inputv=False)
ml("tam", "Ceiling: every adult with diabetes, once a year", f"={B('dm')}*{a('p_pt')}", "PKR a year at the Base price. About PKR 8.6 billion, as in the deck.", inputv=False, bold=True)
ml("sam", "Reachable: diagnosed adults, once a year", f"={B('dx')}*{a('p_pt')}", "PKR a year. Only diagnosed patients collect medicine at a counter.", inputv=False, bold=True)
ml("som", "Base case in the last quarter, as a yearly rate", f"=Base!N{ROW['rev']}*4", "PKR a year", inputv=False, bold=True)
ml("somp", "Base case as a share of the reachable market", f"=IF({B('sam')}=0,0,{B('som')}/{B('sam')})", "", '0.00%', False)
ml("out", "Pharmacies and medicine outlets", 60000, "Middle of the contested 40,000 to 80,000 range (Business Recorder)")
ml("outp", "Base case counters at month 36, as a share of outlets", f"=Base!N{ROW['cnt']}/{B('out')}", "", '0.00%', False)
ml("per", "Diagnosed patients per outlet, on average", f"={B('dx')}/{B('out')}", "Worked out", NUM, False)
ml("need", "Patients each Base counter screens in a year", f"={a('ppd')}*{a('days')}*4", "Assumptions sheet", NUM, False)
ml("rat", "Base volume compared with the average outlet", f"=IF({B('per')}=0,0,{B('need')}/{B('per')})", "Above 100% means the plan depends on busier pharmacies than average. Choose pilot counters with this in mind.", PCT, False, True)
ml("camp", "Private retinal exam, low end", 2000, "Deck range PKR 2,000 to 5,000, a planning figure to be confirmed")
ml("comp", "Nigahban price as a share of that", f"={a('p_pt')}/{B('camp')}", "", PCT, False)

# ------------------------------------------------------------ pilot size
P = sheet("Pilot size", [66, 18, 80], "Is a 50-counter pilot big enough?", "Counters, not patients, are randomised, so patients at one counter count for less than independent patients.")
head(P, 4, ["", "Value", "Note"])
m2 = {}
def pl(k, label, v, note, fmt=NUM, i=True, bold=False):
    n = 5 + len(m2); m2[k] = n
    put(P, f"A{n}", label, bold=bold); put(P, f"B{n}", v, fmt, color="0000FF" if i else INK, bold=bold, h="right"); put(P, f"C{n}", note, color=MUTE, wrap=True)
    for c in "ABC": P[f"{c}{n}"].border = Border(bottom=thin)
D = lambda k: f"B{m2[k]}"
pl("p0", "Attendance with a paper slip", f"={a('att0')}", "Chauhan 2025. Phase 1 replaces this with a Pakistani figure.", PCT, False)
pl("p1", "Attendance worth detecting", .22, "A smaller gain than the Base target, so the pilot is not sized on hope.", PCT)
pl("z", "Standard constant for 5% significance and 80% power", 7.849, "(1.960 + 0.842) squared", "0.000")
pl("icc", "How alike patients at one counter are (ICC)", .02, "Planning assumption. A biostatistician should set it from Phase 1.", "0.000")
pl("ref", "Patients sent to a doctor during the pilot, both arms", f"=SUM(Base!C{ROW['bill']}:F{ROW['bill']})*({a('read')}+{a('refer')})", "Base case volumes", NUM, False)
pl("m", "Patients per counter", f"={D('ref')}/{a('pilot_n')}", "", NUM1, False)
pl("n1", "Patients needed per arm, if they were independent", f"=ROUNDUP({D('z')}*({D('p0')}*(1-{D('p0')})+{D('p1')}*(1-{D('p1')}))/({D('p1')}-{D('p0')})^2,0)", "", NUM, False)
pl("de", "Adjustment for sharing a counter", f"=1+({D('m')}-1)*{D('icc')}", "", "0.00", False)
pl("tot", "Patients needed in total", f"=ROUNDUP(2*{D('n1')}*{D('de')},0)", "", NUM, False, True)
pl("ok", "Expected, compared with needed", f"={D('ref')}/{D('tot')}", "Above 100% means 50 counters should be enough under these assumptions.", PCT, False, True)
pl("low", "The same, if counters see half as many patients", f"={D('ref')}/2/ROUNDUP(2*{D('n1')}*(1+({D('m')}/2-1)*{D('icc')}),0)", "The margin is thin if volume disappoints.", PCT, False)

# ------------------------------------------------------------ funding
G = sheet("Funding", [58, 17, 17, 17, 17, 52], "How much money, and what it buys", "Each round pays for one phase. Later rounds are only worth raising if the phase before them passes.")
def fcol(sc, k, i, j): return f"SUM({sc}!{Q[i]}{ROW[k]}:{Q[j]}{ROW[k]})"
head(G, 4, ["Funding needed, PKR"] + SC + ["Base, US$", "What it proves"])
rounds = [("Phase 1: Validate, months 0 to 6", "C", "Does it work on Pakistani eyes, through a phone lens? How many referred Pakistanis attend?"),
          ("Phase 2: Pilot, months 6 to 12", "E", "Does it get more patients to a doctor than a paper slip?"),
          ("Phase 3: Register and scale, months 12 to 36", "G", "Will DRAP register it, and will sponsors and patients pay?")]
for i, (t, c, why) in enumerate(rounds):
    n = 5 + i
    put(G, f"A{n}", t)
    for cc, sc in zip("BCD", SC): put(G, f"{cc}{n}", f"={sc}!{c}{ROW['fund']}", PKR, color="008000", h="right")
    put(G, f"E{n}", f"=C{n}/$B$25", '#,##0', h="right"); put(G, f"F{n}", why, color=MUTE, wrap=True); G.row_dimensions[n].height = 28
put(G, "A8", "Total over three years", bold=True)
for c in "BCDE": put(G, f"{c}8", f"=SUM({c}5:{c}7)", PKR, bold=True, h="right"); G[f"{c}8"].border = Border(top=Side(style="thin", color=INK))
put(G, "A10", "Where the Phase 1 money goes (Base case)", bold=True, color=BLUE, size=11)
head(G, 11, ["", "PKR", "Share", "", "", "Buys"])
use = [("Pakistani image study and the attendance baseline", "k3", 0, 1, "About 5,000 graded images, ethics review, company set-up"),
       ("Lens kits for the first 50 counters", "k1", 0, 1, "Bought in month 4 to 6, so the pilot can start on time"),
       ("Founder and co-founders", "e1", 0, 1, "Founder, part-time ophthalmologist, hardware engineer"),
       ("Research coordinator", "e2", 0, 1, "Runs collection and follow-up calls"),
       ("Running costs", "e7", 0, 1, "Office, travel and tools. Incubation space assumed free")]
for i, (t, k, p, q, b) in enumerate(use):
    n = 12 + i
    put(G, f"A{n}", t); put(G, f"B{n}", "=-" + fcol("Base", k, p, q), PKR, color="008000", h="right"); put(G, f"C{n}", f"=B{n}/B$18", PCT, h="right"); put(G, f"F{n}", b, color=MUTE, wrap=True)
put(G, "A17", "Contingency and rounding"); put(G, "B17", "=B18-SUM(B12:B16)", PKR, h="right"); put(G, "C17", "=B17/B$18", PCT, h="right")
put(G, "A18", "Phase 1 round", bold=True); put(G, "B18", "=C5", PKR, bold=True, h="right"); put(G, "C18", "=SUM(C12:C17)", PCT, bold=True, h="right")
for c in "ABC": G[f"{c}18"].border = Border(top=Side(style="thin", color=INK))
put(G, "A20", "Against the HealthaCon prize", bold=True, color=BLUE, size=11)
put(G, "A21", "First prize, PKR"); put(G, "B21", 500000, PKR, color="0000FF", h="right"); put(G, "F21", "Business Recorder, December 2026: PKR 500,000, 300,000 and 200,000", color=MUTE, wrap=True)
put(G, "A22", "Share of Phase 1 it would cover"); put(G, "B22", "=B21/B18", PCT, h="right")
put(G, "A23", "Still to raise for Phase 1, PKR"); put(G, "B23", "=B18-B21", PKR, bold=True, h="right")
put(G, "A27", "How small could Phase 1 be? (Base case)", bold=True, color=BLUE, size=11)
small = [("Phase 1 spending before contingency", f"=-Base!D{ROW['cum']}", "From the Base sheet"),
         ("Buy the pilot kits in Phase 2 instead", "=-B13", "Phase 2 then costs more by the same amount"),
         ("Founder and co-founders take no pay until Phase 2", "=-B14", "Would need their agreement, and fair equity"),
         ("ICCBS supplies images, graders and a clinic camera", f"=-({a('img')}*({a('img_c')}+{a('grd')})+{a('cam')})", "This is the ask to ICCBS. Not agreed")]
for i, (t, v, b) in enumerate(small):
    put(G, f"A{28+i}", t); put(G, f"B{28+i}", v, PKR, color="008000", h="right"); put(G, f"F{28+i}", b, color=MUTE, wrap=True)
put(G, "A32", "Smallest Phase 1, with contingency", bold=True); put(G, "B32", f"=ROUNDUP(SUM(B28:B31)*(1+{a('cont')})/100000,0)*100000", PKR, bold=True, h="right")
put(G, "A33", "Share a first prize would cover"); put(G, "B33", "=B21/B32", PCT, h="right")
for c in "AB": G[f"{c}32"].border = Border(top=Side(style="thin", color=INK))
put(G, "A35", "What drives the Phase 3 round (Base case)", bold=True, color=BLUE, size=11)
for i, (t, f_) in enumerate([("Lens kits and training for new counters", "=-" + fcol("Base", "k1", 4, 11) + "-" + fcol("Base", "k2", 4, 11)),
                             ("Registration and quality system", "=-" + fcol("Base", "k5", 4, 11)),
                             ("Team and running costs not yet covered by screens", "=-" + fcol("Base", "op", 4, 11))]):
    put(G, f"A{36+i}", t); put(G, f"B{36+i}", f_, PKR, color="008000", h="right")
put(G, "F36", "The part a sponsor could pay for directly", color=MUTE, wrap=True)
put(G, "A25", "PKR per US$"); put(G, "B25", 276, NUM, color="0000FF", h="right"); put(G, "F25", "State Bank of Pakistan customer rates, 18 December 2026: 275.86 to 276.31", color=MUTE, wrap=True)

# ------------------------------------------------------------ summary
Z = wb["Sheet"]; Z.title = "Summary"; Z.sheet_view.showGridLines = False
for i, w in enumerate([50, 18, 18, 18, 4, 62], 1): Z.column_dimensions[L(i)].width = w
put(Z, "A1", "Nigahban financial model", bold=True, size=18); Z.row_dimensions[1].height = 28
put(Z, "A2", "Dr Uzair Ahmad, Pharm.D. HealthaCon 2027. December 2026. PKR.", color=MUTE)
put(Z, "A3", "A planning model, not a forecast. No customer, sponsor or investor has agreed to any number in it.", bold=True, color="B42318")
head(Z, 5, ["Three years"] + SC)
kp = [("Funding needed for Phase 1", lambda s: f"={s}!C{ROW['fund']}", PKR, True),
      ("Funding needed over three years", lambda s: f"=SUM({s}!C{ROW['fund']}:N{ROW['fund']})", PKR, False),
      ("Deepest point in cash, before funding", lambda s: f"=MIN({s}!C{ROW['cum']}:N{ROW['cum']})", PKR, False),
      ("Counters live at month 36", lambda s: f"={s}!N{ROW['cnt']}", NUM, False),
      ("Patients screened in three years", lambda s: f"=SUM({s}!O{ROW['pat']}:Q{ROW['pat']})", NUM, False),
      ("Revenue in year 3", lambda s: f"={s}!Q{ROW['rev']}", PKR, False),
      ("Operating result in the last quarter", lambda s: f"={s}!N{ROW['op']}", PKR, True),
      ("First quarter the operation covers its team", lambda s: f"=IFERROR(\"Q\"&MATCH(1,{s}!C{ROW['ok']}:N{ROW['ok']},0),\"after Q12\")", None, True),
      ("Left for Nigahban from each screen", lambda s: f"='One screen'!{dict(zip(SC,'BCD'))[s]}{u['left']}", PKR, False),
      ("Counters needed to cover the team", lambda s: f"='One screen'!{dict(zip(SC,'BCD'))[s]}{u['be']}", NUM, False),
      ("Patients with referable disease sent to a doctor", lambda s: f"=SUM({s}!O{ROW['i1']}:Q{ROW['i1']})", NUM, False),
      ("Extra patients seen, against a paper slip", lambda s: f"=SUM({s}!O{ROW['i3']}:Q{ROW['i3']})-SUM({s}!O{ROW['i2']}:Q{ROW['i2']})", NUM, False)]
for i, (t, fn, fm, b) in enumerate(kp):
    n = 6 + i
    put(Z, f"A{n}", t, bold=b)
    for c, sc in zip("BCD", SC): put(Z, f"{c}{n}", fn(sc), fm, bold=b, h="right", color="008000", fill=PALE if c == "C" else None)
    for c in "ABCD": Z[f"{c}{n}"].border = Border(bottom=thin)
put(Z, "F5", "How to use this file", bold=True, color="FFFFFF", fill=INK)
for i, t in enumerate(["Change only blue numbers, on the Assumptions, Market, Pilot size and Funding sheets.",
                       "Yellow inputs matter most. Replace them first, with a quote or with pilot data.",
                       "Example: to test a PKR 400 price, set both price rows on Assumptions to 400. Every sheet updates.",
                       "Black is a formula. Green comes from another sheet.",
                       "Cautious: no sponsor for the pilot, late registration, half the patients, expensive lenses, no gain in attendance.",
                       "Strong: more patients a day, earlier registration, cheaper lenses.",
                       "Registry revenue is zero in every case.",
                       "Sources sit beside each input."]):
    put(Z, f"F{6+i}", t, wrap=True, color=INK); Z.row_dimensions[6 + i].height = 28


def style(ch, t, w, h):
    ch.title = t; ch.width, ch.height = w, h; ch.roundedCorners = False
    ch.title.overlay = False
    ch.legend.position = "b"; ch.legend.overlay = False
    ch.x_axis.delete = ch.y_axis.delete = False
    ch.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill=LINE, w=6350))
    cp = CharacterProperties(sz=1200, b=True, solidFill=INK, latin=TF(typeface=F))
    ch.title.tx.rich.p[0].pPr = ParagraphProperties(defRPr=cp)
    for run in ch.title.tx.rich.p[0].r or []: run.rPr = cp
    small_ = RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=CharacterProperties(sz=900, solidFill=MUTE, latin=TF(typeface=F))), endParaRPr=CharacterProperties())])
    ch.x_axis.txPr = small_; ch.y_axis.txPr = copy(small_); ch.legend.txPr = copy(small_)
    ch.y_axis.numFmt = '#,##0'; ch.y_axis.number_format = '#,##0.0'
    ch.x_axis.tickLblPos = "low"


# chart data in PKR million, on its own sheet
K = sheet("Chart data", [34] + [10] * 12, "Chart data", "PKR million. Formulas only: feeds the charts on Summary.")
head(K, 4, [""] + [f"Q{i}" for i in range(1, 13)])
rowsK = [("Cautious", "Cautious", "cum", 1), ("Base", "Base", "cum", 1), ("Strong", "Strong", "cum", 1),
         ("Base revenue", "Base", "rev", 1), ("Base people and running costs", "Base", "ovh", -1), ("Base left after screens", "Base", "cm", 1)]
for i, (t, sc, k, sg) in enumerate(rowsK):
    put(K, f"A{5+i}", t)
    for j, c in enumerate(Q): put(K, f"{L(2+j)}{5+i}", f"={'-' if sg < 0 else ''}{sc}!{c}{ROW[k]}/1000000", '0.00;(0.00);"-"', color="008000", h="right")
lc = LineChart()
lc.add_data(Reference(K, min_col=1, max_col=13, min_row=5, max_row=7), from_rows=True, titles_from_data=True)
lc.set_categories(Reference(K, min_col=2, max_col=13, min_row=4))
style(lc, "Running total of cash before funding, PKR million", 16, 8.5)
for se, col in zip(lc.series, ["C8281C", BLUE, "0B0D14"]):
    se.graphicalProperties.line.solidFill = col; se.graphicalProperties.line.width = 28000; se.smooth = False
Z.add_chart(lc, "A20")
bc = BarChart(); bc.type = "col"
bc.add_data(Reference(K, min_col=1, max_col=13, min_row=9, max_row=10), from_rows=True, titles_from_data=True)
bc.set_categories(Reference(K, min_col=2, max_col=13, min_row=4))
style(bc, "Base case: income from screens against team cost, PKR million", 17, 8.5)
for se, col in zip(bc.series, ["8FADFF", BLUE]): se.graphicalProperties.solidFill = col
bc.gapWidth = 60
Z.add_chart(bc, "D20")
for i in range(14, 19): Z.row_dimensions[i].height = 22

order = ["Summary", "Funding", "Assumptions", "Base", "Cautious", "Strong", "One screen", "Market", "Pilot size", "Chart data"]
wb._sheets = [wb[n] for n in order]
wb["Summary"].sheet_properties.tabColor = BLUE; wb["Assumptions"].sheet_properties.tabColor = "FFC000"
for ws in wb:
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.properties.creator = "Dr Uzair Ahmad, Pharm.D"; wb.properties.title = "Nigahban financial model"
out = HERE / "nigahban-financial-model.xlsx"
wb.save(out)
(HERE / "rows.json").write_text(json.dumps({"ROW": ROW, "u": u, "m": m, "m2": m2, "R": R}))
print(out)
