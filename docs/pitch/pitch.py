"""Builds pitch.html from numbers.json, levers.json and app_parity.json. Then: node docs/pitch/pitch_pdf.js"""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent
D, LV = json.loads((H/"numbers.json").read_text()), json.loads((H/"levers.json").read_text())
PA = json.loads((H.parent.parent/"reports"/"app_parity.json").read_text())
S, Y, R, U, M, PI, PT = D["summary"], D["year"], D["rounds"], D["screen"], D["market"], D["pilot"], D["patients"]
P2, CL, AL = PT["patients_both_eyes"], PT["eyes_patient_not_in_training"], PT["eyes_all"]
m = lambda v, d=1: f"{v/1e6:,.{d}f}".replace("-", "−")
n = lambda v: f"{v:,.0f}".replace("-", "−")
pc = lambda v, d=1: f"{100*v:.{d}f}%"
def T(head, rows, right=(), total=()):
    c = lambda i: ' class="r"' if i in right else ""
    return ("<table><thead><tr>" + "".join(f"<th{c(i)}>{h}</th>" for i, h in enumerate(head)) + "</tr></thead><tbody>"
            + "".join(f'<tr{" class=t" if j in total else ""}>' + "".join(f"<td{c(i)}>{v}</td>" for i, v in enumerate(r)) + "</tr>" for j, r in enumerate(rows)) + "</tbody></table>")
UL = lambda *a: "<ul>" + "".join(f"<li>{x}</li>" for x in a) + "</ul>"
def cash():
    X, Yp = lambda i: 46+i*48.5, lambda v: 14+(-v/1e6)*2.3
    g = "".join(f'<line x1="46" x2="580" y1="{Yp(-t*1e6)}" y2="{Yp(-t*1e6)}" stroke="#d5d6d3"/><text x="38" y="{Yp(-t*1e6)+4}" text-anchor="end">{"−" if t else ""}{t}</text>' for t in (0, 20, 40, 60, 80))
    g += "".join(f'<text x="{X(i)}" y="218" text-anchor="middle">Q{i+1}</text>' for i in range(12))
    for s, c in (("Strong", "#0b0d14"), ("Base", "#2f5bf0"), ("Cautious", "#e08a1e")):
        v = D["cum"][s]; g += f'<polyline fill="none" stroke="{c}" stroke-width="2.5" points="{" ".join(f"{X(i):.1f},{Yp(q):.1f}" for i, q in enumerate(v))}"/><text x="588" y="{Yp(v[-1])+4+(5 if s=="Cautious" else -5 if s=="Base" else 0):.1f}" font-weight="600">{s} {m(v[-1])}</text>'
    return f'<svg viewBox="0 0 690 226" role="img" aria-label="Running total of cash by scenario">{g}</svg>'
def split():
    a = [("Go home", P2["home"]["share"], "#2f5bf0"), ("Doctor reads the photos", P2["photo_read_by_doctor"]["share"], "#4d5468"), ("See a doctor in person", P2["referred_in_person"]["share"], "#0b0d14")]
    x, g = 0, ""
    for t, v, c in a:
        g += f'<rect x="{x+1:.1f}" y="4" width="{690*v-2:.1f}" height="50" rx="4" fill="{c}"/><text x="{x+12:.1f}" y="36" style="fill:#fff;font-size:20px;font-weight:600">{round(1000*v)}</text><text x="{x+2:.1f}" y="72">{t}</text>'; x += 690*v
    return f'<svg viewBox="0 0 690 78" role="img" aria-label="Where 1,000 patients go">{g}</svg>'

fix = LV[3]; small = D["small"][4][1]; p1 = R[0][1]
home = lambda v: f"{100*v:.1f}%"
secs = []
def sec(t, body, run=False): secs.append((t, body, run))

sec("The pitch in one page", f"""
<p class="lead">Nigahban checks the eyes of people with diabetes at the pharmacy counter, without internet, and then works to get those who need a doctor to one.</p>
<div class="k"><div><b>34.5M</b>adults in Pakistan have diabetes. Each needs an eye check every year.</div><div><b>14.5%</b>of referred patients saw a doctor in a study of AI eye screening in Indian Punjab.</div><div><b>1.5×</b>as many patients covered by each eye doctor, on our US test data.</div><div><b>PKR {m(p1)}M</b>to find out in six months whether it works on Pakistani eyes.</div></div>
{UL("<b>Problem.</b> Diabetes damages the retina with no warning. Caught early it can be treated. Pakistan has about 3,500 eye doctors, far too few to check everyone.",
"<b>What others miss.</b> AI can already find the disease. Most referred patients then do not go, because of cost, travel, or not knowing why it matters.",
"<b>What we built.</b> A working app that grades a retina photo on the phone, says when it is unsure, plans the referral in Urdu, and reminds the pharmacist to call until the patient has been seen.",
f"<b>Evidence so far.</b> On 7,026 unseen US eyes: 0.911 AUC for disease that needs a referral, 0.961 for sight at risk. It has not been tested on Pakistani patients or on phone photos.",
f"<b>Business.</b> PKR 250 a screen, paid by a sponsor or the patient, leaves about PKR {n(U['left'][1])}. At that price the plan does not cover its team within three years. At PKR 400, with a sponsor buying the lenses, it does in quarter {fix[3][1:]}, and needs PKR {m(fix[1])} million in place of {m(LV[0][1])} million.",
"<b>Team.</b> Built alone by Dr Uzair Ahmad, Pharm.D. Looking for an ophthalmologist and a hardware engineer as co-founders.")}
<div class="box"><h2>The ask</h2><p><b>ICCBS:</b> retinal images, graders, ethics review and incubation. <b>PharmEvo:</b> 50 pharmacy counters, and lenses through a patient-support programme. <b>Funding:</b> PKR {m(p1)} million for the first six months, or about PKR {m(small)} million if ICCBS supplies the images and founders defer their pay. None of this has been agreed.</p></div>""")

sec("The problem", f"""
<p>Diabetic retinopathy is damage to the blood vessels at the back of the eye. It gives no early sign: a person can have severe disease and still see well. Laser and injections can save sight if it is found in time, so everyone with diabetes is advised to have their eyes checked every year.</p>
{T(["In Pakistan", "", "Source"], [["Adults with diabetes, 2024", "34.5 million", "IDF Diabetes Atlas, 11th edition"], ["Expected by 2050", "70.2 million", "Same"], ["Not yet diagnosed", "26.9%", "Same"], ["People with diabetes who have any retinopathy", "28.8%", "Mumtaz et al., 2018"], ["Whose sight is threatened", "8.6%", "Same"], ["Eye doctors", "about 3,500", "About 15 per million people"]], {1})}
<p>If those doctors shared the yearly checks equally, each would do 39 diabetic eye exams every working day, before seeing any other patient. That cannot happen. Someone else has to do the first check.</p>
<h2>Finding the disease is only half of it</h2>
<p>In Indian Punjab, researchers ran AI eye screening and referred 159 people. Within a month, 23 had seen a doctor: 14.5%. The others spoke of cost, travel, and not understanding why it mattered. The study was small, with older adults during COVID-19, so the figure may be different here. We found no Pakistani figure at all. Measuring it is our first study.</p>
<h2>Why the pharmacy</h2>
{UL("People with diabetes come back every month for medicine, so a missed appointment is noticed.", "They already ask the pharmacist for advice, in their own language.", "There are an estimated 40,000 to 80,000 outlets. The number is contested.", "The pharmacy already has the phone. It needs a lens and a day of training.")}
<p class="n">These four points are our reasoning from pharmacy practice. The pilot tests whether they hold.</p>""")

sec("The product", f"""
<p>Nigahban runs in the browser of an ordinary phone. After the first visit it needs no internet. Photographs stay on the phone.</p>
<div class="sh"><div><img src="img/screen.png" alt=""><b>1. Photograph.</b> Both eyes, through a lens on the phone. A dark or blurred photo is refused.</div><div><img src="img/result.png" alt=""><b>2. Grade.</b> Two small models read the photo on the phone and list every grade that is still possible.</div><div><img src="img/plan.png" alt=""><b>3. Plan.</b> It asks what would stop the patient going, then picks a clinic, writes the letter and explains it in spoken Urdu.</div><div><img src="img/registry.png" alt=""><b>4. Chase.</b> It lists who to call today, until each patient has been seen.</div></div>
<h2>What it does when it is unsure</h2>
<p>Most tools give one answer, even when guessing. Nigahban keeps every grade it cannot rule out, using a method called conformal prediction. Grades run from 0 (healthy) to 4 (most severe).</p>
{T(["Grades still possible", "What happens"], [["Only 0, or only 1, in both eyes", "Go home. Check again in a year."], ["0 and 1 are both possible", "A doctor reads the photograph before the patient is reassured. Nobody travels yet."], ["Worst possible grade is 2", "See an eye doctor in 4 to 8 weeks."], ["Worst possible grade is 3 or 4", "See an eye doctor within 2 weeks."], ["Photo cannot be read", "Retake it. If it still fails, refer the patient."]])}
<h2>The case manager</h2>
<p>The planning step is a small agent that works in order: read the result, read the patient’s barrier, search the clinic list for a match, write the plan, set the follow-up dates. If money is the problem it looks for a free hospital, such as LRBT in Korangi. It works offline from a fixed protocol, and shows each step so the pharmacist can check it.</p>
<h2>What it does not do</h2>
<p>It does not diagnose, prescribe or choose treatment. It sorts patients and refers them. A doctor decides.</p>""")

sec("The evidence", f"""
<p>The model was trained on public American photographs (EyePACS) and tested on 7,026 eyes it had never seen. A second model, for eight other eye conditions, was trained and tested on Chinese photographs (ODIR-5K).</p>
<h2>How well it finds disease</h2>
{T(["Measure", "All 7,026 test eyes", "1,988 eyes of patients never in training"], [["Disease that needs a referral, AUC", f"{AL['referable_auc']:.3f}", f"{CL['referable_auc']:.3f}"], ["Sight at risk, AUC", f"{AL['sight_threatening_auc']:.3f}", f"{CL['sight_threatening_auc']:.3f}"], ["Caught at 90% specificity", "75.9%", "76.0%"], ["True grade is in the list (target 90%)", pc(AL['coverage']), pc(CL['coverage'])], ["Referable eyes sent to a doctor", f"{AL['referable_sent']['k']:,} of {AL['referable_sent']['n']:,}, {pc(AL['referable_sent']['share'])}", f"{CL['referable_sent']['k']} of {CL['referable_sent']['n']}, {pc(CL['referable_sent']['share'])}"], ["Eyes with sight at risk sent to a doctor", f"{AL['sight_threatening_sent']['k']} of {AL['sight_threatening_sent']['n']}, {pc(AL['sight_threatening_sent']['share'])}", f"{CL['sight_threatening_sent']['k']} of {CL['sight_threatening_sent']['n']}, {pc(CL['sight_threatening_sent']['share'])}"]], {1, 2})}
<p>The second column matters. The public dataset is split by eye, so 5,038 test eyes belong to patients whose other eye was used in training, which could flatter the result. On patients the model never met, the referral score is the same. The sight-at-risk score is a little lower, at {CL['sight_threatening_auc']:.3f}.</p>
<h2>What happens to 1,000 patients</h2>
{split()}
<p class="n">719 test patients with both eyes in the test set, scaled to 1,000 and rounded. US patients.</p>
<p>About {round(1000*P2['home']['share'])} in 1,000 need no specialist, so each specialist could cover about one and a half times as many patients. The cost is {P2['home_missed']['k']} of 719 patients, about {round(1000*P2['home_missed']['share'])} in 1,000, sent home with disease that needed a referral. By patient, {P2['referable_sent']['k']} of {P2['referable_sent']['n']} with referable disease were sent to a doctor ({pc(P2['referable_sent']['share'])}, 95% range {pc(P2['referable_sent']['ci95'][0])} to {pc(P2['referable_sent']['ci95'][1])}).</p>
<h2>Does the app do what was tested?</h2>
<p>We ran the app itself, in a browser, on all {PA['eyes']:,} test photographs. It gave the same list of grades as the test system on {pc(PA['same_set'])} of eyes, and would send {home(PA['home_app'])} of eyes home, against {home(PA['home_pipeline'])}. It missed {PA['missed_app']} referable eyes, against {PA['missed_pipeline']}. An earlier version matched less well because the browser shrank photos differently; that was fixed in December 2026.</p>
<h2>A simpler rule did better on one measure</h2>
<p>At the same workload, a plain risk cut-off caught 93.5% of referable eyes, against 88.3% for our rule. That cut-off was chosen on the same test eyes, which favours it. Phase 1 compares both on Pakistani eyes, and the better one stays.</p>
<h2>Other eye conditions</h2>
<p>The second model scored 0.878 average AUC on 1,158 eyes. It is shown as a hint only, and never changes the diabetes result.</p>""")

sec("Competitors", f"""
{T(["Tool", "Tested on", "Caught / correctly cleared", "Works offline", "Plans and chases the referral"], [["Remidio Medios, India", "Clinic patients, prospective", "93.0% / 92.5%", "Yes", "Not found"], ["EyeArt, USA", "Multicentre trial, FDA cleared", "95.5% / 85.0%", "No", "Not found"], ["IDx-DR, USA", "Pivotal trial, FDA cleared", "87% / 90%", "Clinic device", "Not found"], ["Bajwa et al., Hyderabad", "Pakistani hospital patients", "Research study", "Not stated", "Not found"], ["Nigahban", "Held-out US images only", "75.9% / 90.0%", "Yes", "Yes"]], (), {4})}
<p class="n">Different studies, patients and definitions, so read across with care. “Not found” means we looked at public material and did not see it.</p>
<p>Remidio already works offline on a phone, and finds disease better than our model does today. We are not selling a better detector, and working offline is not new. What we did not find elsewhere is the second half: planning the referral around the patient, then chasing it. The detector is a replaceable part. If a partner brings a better one, the rest still works.</p>
<h2>What would be hard to copy</h2>
{UL("Trained counters that patients return to every month.", "Pakistani data on who attends and why, which nobody seems to have.", "Clinic routing, letters and spoken guidance built for Urdu speakers.")}
<p>None of these exists at scale yet. They come from doing the pilot first.</p>""")

sec("What is not proven, and patient safety", f"""
{T(["Open question", "Where we stand", "How we close it"], [["Pakistani eyes", "Trained on US and Chinese photographs. Never tested on Pakistani patients.", "Phase 1: about 5,000 local images with ICCBS"], ["Phone photographs", "All tests used clinic-camera images. A phone lens is harder to use.", "Phase 1: phone and clinic camera on the same eyes"], ["Does follow-up work?", "Built and working. No patient has used it.", "Phase 2: randomised against a paper slip"], ["Legal status", "A research prototype, not registered with DRAP.", "Ethics approval, then registration"]])}
<h2>How patients are protected</h2>
{UL("<b>Unsure means a doctor.</b> A patient goes home only when each eye has a single possible grade, and it is 0 or 1.", "<b>Everyone is recalled in a year,</b> because some disease will be missed.", "<b>Bad photos are refused.</b> If a second try fails, the patient is referred.", "<b>Photos stay on the phone.</b> There is no account and no upload.", "<b>The result is explained in plain Urdu,</b> with the reason to go and what it costs.", "<b>Every missed case found in the studies is reviewed</b> by the clinical lead before the next phase starts.")}
<h2>Rules and approvals</h2>
<p>Phases 1 and 2 are research, so they need ethics approval and written consent. Selling screens to patients waits for registration with DRAP as a medical device. The registration fee we found is about PKR 26,100, from a notice of August 2025 that may since have changed. The larger cost is the quality system and technical file, which we put at PKR 2.5 million until we have a quote.</p>""")

L = U; b = lambda k: n(abs(U[k][1]))
sec("The business", f"""
<h2>Who pays</h2>
{T(["Payer", "What they pay for", "When"], [["Sponsor, such as a company’s patient-support programme", "PKR 250 a screen, and possibly the lenses", "From the pilot"], ["Patient", "PKR 250 a screen, shared with the pharmacy", "After DRAP registration"], ["National registry of anonymous results, with consent", "Research and planning", "Not counted. Income is zero in every case"]])}
<p>A private retinal exam costs roughly PKR 2,000 to 5,000. That is a planning figure we still need to confirm.</p>
<h2>What one screen earns</h2>
{T(["PKR, Base case", ""], [["Price", "250"], ["Pharmacy’s share", "−"+b("sh")], ["Doctor reading photos, spread over all patients", "−"+b("rd")], ["Follow-up calls and SMS", "−"+b("fu")], ["Lens wear and consumables", "−"+b("we")], ["Payment fee and turnover tax", "−"+b("ft")], ["Left for Nigahban", b("left")]], {1}, {6})}
<p>A counter costs about PKR {n(U['setup'][1])} to set up. With 1.5 patients a day it pays that back in about {U['pay'][1]:.0f} months, before any share of the team’s cost.</p>
<h2>How big it could be</h2>
{T(["", ""], [["Every adult with diabetes, once a year, at PKR 250", f"PKR {M['tam']/1e9:.1f} billion a year"], ["Only those already diagnosed", f"PKR {M['sam']/1e9:.1f} billion a year"], ["Base plan at the end of year 3, as a yearly rate", f"PKR {m(M['som'])} million, {pc(M['somp'])} of the diagnosed market"]], {1})}
<p>The first two are ceilings, not forecasts. One check keeps the plan honest: the average outlet has about {n(M['per'])} diagnosed customers, and the Base plan needs {n(M['need'])} screens a year from each counter. So pilot counters must be busier than average.</p>""")

yr = Y["Base"]
sec("The financial plan", f"""
<p>The workbook <b>nigahban-financial-model.xlsx</b> holds every input, its source, and three cases. Most costs are planning assumptions, not quotes. No customer, sponsor or investor has agreed to any of them.</p>
{T(["PKR million unless stated", "Cautious", "Base", "Strong"], [["Funding, three years", *map(m, S["Funding needed over three years"])], ["Funding, Phase 1 only", *map(m, S["Funding needed for Phase 1"])], ["Counters at month 36", *map(n, S["Counters live at month 36"])], ["Patients screened, three years", *map(n, S["Patients screened in three years"])], ["Revenue, year 3", *map(m, S["Revenue in year 3"])], ["Result in the last quarter, before kits", *map(m, S["Operating result in the last quarter"])], ["Screens cover the team from", *[v if v != "after Q12" else "After Q12" for v in S["First quarter the operation covers its team"]]]], {1, 2, 3})}
<p><b>Cautious:</b> half the patients, no pilot sponsor, late registration, costly lenses. <b>Strong:</b> more patients a day, earlier registration, cheaper lenses, a PKR 300 price.</p>
<h2>Running total of cash before funding, PKR million</h2>{cash()}
<h2>Base case by year</h2>
{T(["PKR million", "Year 1", "Year 2", "Year 3"], [["Revenue", *map(m, yr["rev"])], ["Left after the cost of screens", *map(m, yr["cm"])], ["Team and running costs", *map(m, yr["ovh"])], ["Result before kits and studies", *map(m, yr["op"])], ["Kits, studies and registration", *map(m, yr["inv"])], ["Net cash flow", *map(m, yr["net"])], ["Patients screened", *map(n, yr["pat"])], ["Counters at year end", *map(n, yr["cnt"])]], {1, 2, 3}, {5})}
<h2>What would change it</h2>
<p>At PKR 250 the Base case falls short, by PKR {m(-LV[0][2])} million in the last quarter. We would rather say so now. These are the inputs that matter:</p>
{T(["One change to the Base case", "Funding, three years", "Covers the team from", "Counters needed"], [[l[0], m(l[1]), l[3].replace("after", "After"), n(l[4])] for l in LV], {1, 2, 3}, {3})}
<p>A later registration lowers the funding only because fewer counters are opened. Price and lenses are the two decisions we can influence. Together they cut the money needed from PKR {m(LV[0][1])} to {m(fix[1])} million. Whether people will pay PKR 400 is unknown, and the pilot should test it.</p>""")

sec("The future plan", f"""
<p>There are three phases. Each has a gate: if it is not passed, the next one does not start. The gates below are proposals, to be fixed with the clinical lead before each study begins.</p>
<h2>Phase 1: Validate. Months 0 to 6. PKR {m(R[0][1])} million</h2>
{T(["Month", "Work"], [["1", "Register the company. Recruit the ophthalmologist and hardware engineer. Submit the ethics application."], ["2", "Agree image access and grading with ICCBS. Choose and test two or three lenses."], ["2 to 5", "Collect and double-grade about 5,000 images. Photograph the same eyes with a phone and a clinic camera."], ["3 to 6", "Call referred patients to measure how many attend today."], ["6", "Publish the results, good or bad. Fix the counter rule. Order pilot kits."]])}
<p><b>Gate:</b> at least 85% of referable disease caught on Pakistani eyes, and at least 80% of phone photos readable. If not, retrain or use a partner’s detector, and test again.</p>
<h2>Phase 2: Pilot. Months 6 to 12. PKR {m(R[1][1])} million</h2>
{T(["Month", "Work"], [["7", "Train the first 25 counters in Karachi. Sign up the doctors who will read photos."], ["7 to 12", "Run 50 counters: half with Nigahban’s follow-up, half with a paper slip."], ["9 to 12", "Test the price. Hold sponsor talks for lenses and screens."], ["12", "Analyse. Start the DRAP file."]])}
<p><b>Gate:</b> clearly more referred patients seen by a doctor than with the slip.</p>
<h2>Phase 3: Register and scale. Months 12 to 36. PKR {m(R[2][1])} million</h2>
{T(["Quarter", "Work"], [["5 to 7", "Quality system, safety testing and DRAP registration. The pilot counters keep running."], ["8", "Patient-paid screens begin. First 60 new counters."], ["9 to 12", f"Grow to {n(S['Counters live at month 36'][1])} counters in the Base case: Karachi, then Hyderabad and Lahore. Talks with provincial health departments."]])}
<p><b>Gate, every quarter:</b> open new counters only while existing ones earn back their cost.</p>
<h2>After month 36</h2>
<p>These are possibilities, not promises: rural health centres and lady health workers, blood pressure and foot checks at the same visit, other eye diseases, and a national picture of diabetic eye disease built from anonymous results with consent.</p>""")

sec("How the pilot will be judged", f"""
<p>The question is simple: does Nigahban’s follow-up get more referred patients to a doctor than a paper slip?</p>
{T(["Design", ""], [["Who is randomised", "50 counters, half to each arm. A pharmacist cannot forget the follow-up for every second patient, so whole counters are assigned."], ["Main result", "Seen by an eye doctor within the time given on the plan"], ["Other results", "Readable photos, missed disease, cost per patient seen, and whether patients would pay"], ["Attendance expected with a slip", "14.5%, until Phase 1 gives a Pakistani figure"], ["Gain worth detecting", "From 14.5% to 22%"], ["Referred patients needed", f"About {n(PI['tot'])} in total, for 80% power, allowing for patients at one counter being alike (ICC 0.02)"], ["Referred patients expected", f"About {n(PI['ref'])}, at 1.5 patients a day"], ["If counters see half as many", f"Still {pc(PI['low'],0)} of what is needed, a thin margin"]])}
<p class="n">A planning calculation. A biostatistician must confirm it with Phase 1 data. The financial model aims for 25% attendance with follow-up. That is a target, not a result.</p>""", True)

sec("Risks", T(["Risk", "What it would do", "What we do"], [["Weak on Pakistani eyes or phone photos", "Stops the plan", "Test this first, before any pharmacy. Retrain, or use another detector."], ["Too few patients a day", f"At one patient a day, {n(LV[6][4])} counters are needed to cover the team, against {n(LV[0][4])}", "Choose busy counters. Measure in the pilot before growing."], ["Follow-up does not raise attendance", "Removes the main reason to choose us", f"The pilot finds out, for about PKR {m(R[1][1])} million."], ["Patients will not pay", "Growth depends on sponsors", "Test the price in the pilot. Begin sponsor talks early."], ["Registration takes longer", "No patient-paid screens or new counters", "No expansion is modelled before it."], ["A larger company copies it", "Pressure on price", "Partner early. Build the counters and the attendance data."], ["No clinical co-founder", "The studies cannot start", "First hire. Ask ICCBS for an interim clinical supervisor."], ["Harm from a missed case", "A patient loses sight", "Yearly recall, case review, and insurance after registration."]]), True)

sec("The team", f"""
<p><b>Dr Uzair Ahmad, Pharm.D. Founder.</b> Pharmacist and software builder in Karachi. Designed, trained, tested and built the software alone.</p>
{UL("Pharm.D, Federal Urdu University (FUUAST), Karachi, 2026. Council registration applied for.", "Clinical training at Patel Hospital and Naimat Begum Hospital, 2023 to 2025.", "Provincial Drug Testing Laboratory, regulatory and forensic intern, 2025.", "PharmEvo, Cardio Division, marketing intern, 2026.", "President, FUUAST Pharmacy Society: more than 60 volunteers, more than 127 students trained free.", "11 products built, 7 of them in health.")}
<h2>Who is missing</h2>
{T(["Role", "What they would own"], [["Ophthalmologist, co-founder", "Grading, safety rules, the studies, and the final say on whether it is fit to use"], ["Hardware engineer, co-founder", "The lens, the phone mount and image quality"], ["Later hires", "Research coordinator, quality and regulatory officer, field officers, software engineer, partnerships manager"]])}""")

sec("What we are asking for", f"""
{T(["From", "What", "Why"], [["ICCBS", "About 5,000 retinal images, graders, ethics review and incubation space", "It answers the first question: does it work on Pakistani eyes?"], ["PharmEvo", "Introductions to 50 counters, and a talk about paying for lenses and screens", f"Lenses are the largest single cost of growing. A sponsor buying them saves PKR {m(LV[0][1]-LV[1][1])} million over three years."], ["Funding", f"PKR {m(p1)} million for Phase 1", "Six months, one clear answer"]])}
<h2>Where the Phase 1 money goes</h2>
{T(["", "PKR million"], [[a, m(v, 2)] for a, v in D["phase1"]], {1}, {6})}
<h2>The smallest useful version</h2>
<p>Phase 1 can be done for about PKR {m(small)} million if three things are agreed: pilot kits are bought in Phase 2, the founders take no pay for six months, and ICCBS supplies the images, graders and a clinic camera. A first prize of PKR 500,000 would cover a quarter of that.</p>""", True)

qa = [("Is this accurate enough?", "Not yet for real patients. It catches 75.9% at 90% specificity on US images, and the leaders catch 87% to 96%. By patient, with the doctor-reads-it rule, 95.3% of those with referable disease were sent to a doctor. Phase 1 tests it on Pakistani eyes."),
("Why not just use Remidio?", "We might. Its detector is better than ours today. Our work is what happens after detection, and it can sit on top of any detector."),
("What if it misses someone?", "Some disease will be missed: about 11 in 1,000 patients in our test. So everyone is told to return in a year, unsure results go to a doctor, and it never tells a patient that they do not need an eye doctor again."),
("Is it legal for a pharmacist to do this?", "The pharmacist takes a photograph and refers. They do not diagnose. The studies need ethics approval, and sales wait for DRAP registration. We need a formal legal opinion on this, and do not have one yet."),
("Why would a pharmacy bother?", f"It keeps PKR {b('sh')} of each PKR 250 screen, and its customers have a reason to come back."),
("Why does the plan lose money for three years?", "Because PKR 250 is a low price and lenses cost money to roll out. PKR 400 and a lens sponsor would halve the funding. We will only know what people pay by testing it."),
("What do you do with patient data?", "Photos stay on the phone. The registry idea needs consent and is not in the numbers."),
("What if your main idea fails?", "The pilot tells us within a year. If follow-up does not raise attendance, we publish that and stop, or offer the screening tool to a partner.")]
sec("Questions judges may ask", "".join(f'<div class="q"><b>{q}</b>{a}</div>' for q, a in qa))
sec("The one-minute pitch", """<div class="box"><p>“Thirty-four and a half million adults in Pakistan have diabetes. It can take their sight without any warning, and we do not have enough eye doctors to check them all.</p><p>AI can already find the disease. But when researchers in Indian Punjab tried it, eighty-five percent of the patients who were referred had not seen a doctor a month later.</p><p>I am a pharmacist. These patients come to the pharmacy counter every month. So I built Nigahban. It checks the eye on an ordinary phone, without internet. If it is not sure, it says so and asks a doctor. Then it finds a clinic the patient can afford, explains why in Urdu, and reminds the pharmacist to call until they have been seen.</p><p>The software works today. It has not been tested on Pakistani eyes, and that is why I am here. With your images, fifty counters and eight million rupees, we can find out in six months.”</p></div>""", True)
sec("Sources", "<ol>" + "".join(f"<li>{x}</li>" for x in [
'International Diabetes Federation. <a href="https://diabetesatlas.org/data-by-location/country/pakistan">Diabetes Atlas, 11th edition, Pakistan</a>. 2025.', "Mumtaz et al. Pakistan Journal of Medical Sciences, 2018. Pooled retinopathy prevalence in Pakistan.", "Chauhan et al. JMIR Formative Research 2025;9:e67047. Attendance after AI eye screening, Indian Punjab.", "Gulshan et al. JAMA 2016;316(22):2402–2410.", "Sosale et al. BMJ Open Diabetes Research & Care, 2020. Medios offline AI.", "EyeArt prospective multicentre trial, and IDx-DR pivotal trial. More-than-mild disease.", "Bajwa et al. Diagnostics 2023;13(3):393. SIOVS, Hyderabad.", "Business Recorder. Estimates of pharmacy and medicine outlets.",
'<a href="https://www.brecorder.com/news/40452044/ai-healthcare-startups-to-compete-for-cash-prizes">Business Recorder</a>. HealthaCon prizes.', '<a href="https://wageindicator.org/en-pk/work-in-pakistan/jobs-and-pay/pharmacists">WageIndicator</a> and <a href="https://pk.indeed.com/career/software-engineer/salaries">Indeed</a>. Pay benchmarks.', '<a href="https://www.sbp.org.pk/assets/document/weighted-average-customer-exchange-rates-18-Decemeber-2026.pdf">State Bank of Pakistan</a>. PKR 276 per US$, 18 December 2026.', '<a href="https://www.dra.gov.pk/wp-content/uploads/2025/08/Revised-DRAP-Regulatory-Fee-for-Therapeutic-Goods-01.08.2025.pdf">DRAP</a>. Regulatory fees, 1 August 2025.', 'Our results: reports/evaluation.json, patients.json, workload.json and app_parity.json at <a href="https://github.com/ua6546830-ai/nigahban">github.com/ua6546830-ai/nigahban</a>.']) + "</ol>")

body = "".join(f'<h1 class="c{"" if i in (1, 2, 3, 8) else " run"}">{i}. {t}</h1>{b_}' for i, (t, b_, run) in enumerate(secs, 1))
(H/"pitch.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Nigahban: full pitch document</title><link rel="stylesheet" href="pitch.css"><body>
<div class="cover"><h1>Nigahban</h1><div class="s">Full pitch document: diabetic eye screening at the pharmacy counter, and the follow-up that gets patients to a doctor</div><img src="img/retina.png" alt="Retina photograph"><div class="m"><b>Dr Uzair Ahmad, Pharm.D</b><br>HealthaCon 2027, PharmEvo and ICCBS<br>December 2026<br><br>uzair-portfolio-murex.vercel.app<br>github.com/ua6546830-ai/nigahban<br><br>Research prototype. Not registered with DRAP.</div></div>{body}</body></html>""")
