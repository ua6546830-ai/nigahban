"""Writes every slide of the HealthaCon deck into deck/project/slides/.

Numbers come from reports/evaluation.json and reports/workload.json; roc.json
holds the two test-set ROC curves sampled at 61 points. Asset ids point at the
published deck. Run: python deck/gen_slides.py
"""
import json,math,os,sys
import pathlib
ROOT=pathlib.Path(__file__).resolve().parent
R=str(ROOT/"project")
B=dict(screen="6a1d713ebc0867afac997f963c7b800c",result="5bf38f3c4954000fbce71d3b025ed888",plan="6fecfb79412026108b4fc1b6888429dc",
 registry="462b40cadce7d75fe3c66f4473c47ccb",handover="130b7e5961c6acdc2e4a1004dd148644",retina="204d117cf9c3a6f943050f0553e0c4e8",
 e0="39621b9f5f880e09f959b9a9e87b3c61",e1="34d445487b1fed6f2145acfc3b1424c9",e2="5d63c108d555943044ebb15eca47fe03",
 e3="4a59b62592baacb591cc6e1fec6b0c9a",e4="b50e31f67ae659374698342cfd51902d",miss="8bdfda8ed7ae8b40c4f0feeb209401a2")
INK,PAPER,BLUE,LITE,AMBER,RED,LINE,LINED="#0b0d14","#f1f1ef","#2f5bf0","#8fadff","#e08a1e","#c8281c","#d5d6d3","#2b3248"
def img(k,alt,style,cls=""): return f'<img src="/_blob/{B[k]}" alt="{alt}" class="{cls}" style="{style}">'
def dots(w,h,items,label,cls="wipe"):
    return f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-label="{label}" style="width:{w}px; height:{h}px">'+"".join(items)+"</svg>"
out={}
def slide(id,body,notes,cls="",style="",trans="fade"):
    out[id]=f'<section id="{id}"'+(f' class="{cls}"' if cls else "")+f' data-transition="{trans}"'+(f' style="{style}"' if style else "")+f'>\n{body.strip()}\n<aside>{notes.strip()}</aside>\n</section>\n'

# 1 ---------------------------------------------------------------- cover
slide("cover",f'''
{img("retina","","position:absolute; left:1090px; top:20px; width:1040px; height:1040px; object-fit:cover").replace('alt=""','alt="" data-alt="decorative"')}
<p class="lab">HealthaCon 2027. PharmEvo and ICCBS, University of Karachi</p>
<h1>Nigahban</h1>
<p style="font-size:44px; line-height:1.32; width:880px">An offline eye check at the pharmacy counter that follows the patient until they are treated.</p>
<div class="col" style="gap:8px; margin-top:56px">
<p style="font-weight:600">Dr Uzair Ahmad, Pharm.D</p>
<p class="soft" style="width:880px">Solo founder, Karachi<br>uzair-portfolio-murex.vercel.app</p>
</div>
''','''Assalam-o-alaikum. I am Uzair Ahmad, a Pharm.D graduate from Karachi. This is Nigahban. The word means guardian, and it carries nigah, which means sight.

Most medical AI stops when it finds the disease. I want to talk about what happens to the patient after that.''',cls="dark cover",style="justify-content:center")

# 2 ---------------------------------------------------------------- scale
d=[]
for i in range(100):
    c,r=i%10,i//10
    f=BLUE if i<31 else "none"
    d.append(f'<circle cx="{30+c*64}" cy="{30+r*64}" r="24" fill="{f}" stroke="{BLUE if i<31 else "#9aa0b0"}" stroke-width="2"/>')
slide("scale",f'''
<h2>One in three Pakistani adults has diabetes</h2>
<div class="row" style="gap:120px; align-items:center; flex:1">
{dots(636,636,d,"One hundred circles, 31 of them filled: 31.4 percent of Pakistani adults live with diabetes")}
<div class="col" style="gap:30px; width:900px">
<p class="fig-xl">31.4%</p>
<p class="lead">of adults aged 20 to 79 live with diabetes. That is the highest national rate in the world.</p>
<div class="row" style="margin-top:22px">
<div class="col top grow"><p class="fig">34.5M</p><p class="soft">adults today</p></div>
<div class="col top grow"><p class="fig">70.2M</p><p class="soft">projected for 2050</p></div>
</div>
</div>
</div>
<p class="source">IDF Diabetes Atlas, 11th edition, 2025. Age-standardised prevalence.</p>
''','''Look at the dots. Each one is an adult in this country, and the filled ones have diabetes. Thirty-one in every hundred. No country has a higher rate.

That is thirty-four and a half million people today, and the projection for 2050 is seventy million. Every one of them needs their eyes checked.''')

# 3 ------------------------------------------------------------ blindness
G=[("e0","0","None"),("e1","1","Mild"),("e2","2","Moderate"),("e3","3","Severe"),("e4","4","Proliferative")]
cols="".join(f'<div class="col" style="width:296px; gap:10px">{img(k,f"Retina photograph graded {g}, {n.lower()} retinopathy","width:264px; height:264px","eye")}<p class="lab" style="margin-top:12px">Grade {g}</p><h3>{n}</h3></div>' for k,g,n in G)
slide("blindness",f'''
<h2>Diabetic eye disease stays silent until it is late</h2>
<div style="display:flex; gap:46px">{cols}</div>
<div style="position:relative; width:1664px; height:76px">
<div class="wipe" style="position:absolute; left:0px; top:0px; width:1322px; height:68px; background:{LINED}; border-radius:10px; padding:17px 26px; box-sizing:border-box"><p style="font-size:26px; line-height:1.3">Vision usually feels normal. Treatment works best here.</p></div>
<div style="position:absolute; left:1342px; top:0px; width:322px; height:68px; background:{RED}; border-radius:10px; padding:17px 26px; box-sizing:border-box"><p style="font-size:26px; line-height:1.3">Sight can be lost</p></div>
</div>
<div class="row push" style="gap:64px">
<div class="row grow" style="gap:26px; align-items:center"><p class="fig" style="color:{LITE}">28.8%</p><p class="soft" style="width:480px">of Pakistanis with diabetes already have retinopathy</p></div>
<div class="row grow" style="gap:26px; align-items:center"><p class="fig" style="color:{LITE}">8.6%</p><p class="soft" style="width:480px">have disease that already threatens their sight</p></div>
</div>
<p class="source">Mumtaz et al., 2018: pooled, mostly hospital studies. Photos: EyePACS test set.</p>
''','''These are five real retinas, from healthy on the left to proliferative disease on the right. The patient feels nothing through almost all of it. By the time they notice, the treatable window is closing.

Pooled Pakistani studies put retinopathy at about twenty-nine percent of people with diabetes, and sight-threatening disease at about nine percent. Most of those studies were in hospitals, so the community number may be lower.

If asked about screening coverage: in Pakistani samples, between about a third and three quarters of people with diabetes had never had an eye exam. The range is wide because the studies are small and some are old.''',cls="dark")

# 4 ------------------------------------------------------------ why-fails
slide("why-fails",f'''
<h2>There are too few eye doctors to screen everyone</h2>
<div class="row" style="align-items:flex-end; gap:70px; margin-top:10px">
<p class="fig-xl">39</p>
<p class="lead" style="width:1180px; padding-bottom:18px">diabetic eye exams per ophthalmologist, every working day, to see each patient once a year. That is before any other patient walks in.</p>
</div>
<div class="row" style="align-items:center; gap:26px">
<p class="lead" style="font-weight:600">34.5M patients</p><p class="lead soft">÷</p>
<p class="lead" style="font-weight:600">about 3,500 ophthalmologists</p><p class="lead soft">÷</p>
<p class="lead" style="font-weight:600">250 working days</p>
</div>
<div class="row push">
<div class="col top grow"><h3>No one owns the check</h3><p class="soft">The physician manages sugar. The pharmacist dispenses. The eye doctor waits for a referral.</p></div>
<div class="col top grow"><h3>The camera is far away</h3><p class="soft">Clinic retinal cameras cost roughly US$8,000 to 30,000, so they sit in big-city hospitals.</p></div>
<div class="col top grow"><h3>Cloud AI needs a connection</h3><p class="soft">Load-shedding and weak signal break it, and each scan carries a server cost.</p></div>
</div>
<p class="source">Our arithmetic from IDF 2025 and about 15 ophthalmologists per million. Camera prices are a market estimate.</p>
''','''Here is the arithmetic. Divide thirty-four and a half million patients by about thirty-five hundred ophthalmologists, then by two hundred and fifty working days. Each doctor would do thirty-nine diabetic eye exams a day, every day, before seeing anyone else.

So the country cannot refer its way out of this. Someone has to sort who needs the doctor, and it has to happen where patients already are.''')

# 5 --------------------------------------------------------- real-failure
d=[]
for i in range(159):
    c,r=i%23,i//23
    d.append(f'<circle cx="{36+c*72}" cy="{34+r*62}" r="23" fill="{LITE if i<23 else "none"}" stroke="{LITE if i<23 else "#59627e"}" stroke-width="2"/>')
slide("real-failure",f'''
<h2>After AI screening, 85% of referred patients did not go</h2>
{dots(1656,440,d,"159 circles, one for each patient referred after AI eye screening. Only the first row of 23 is filled: 23 attended.")}
<div class="row push" style="gap:80px; align-items:flex-end">
<p class="fig-xl" style="font-size:190px">14.5%</p>
<div class="col" style="width:930px; gap:16px">
<p class="lead">23 of 159 patients referred after AI eye screening in Indian Punjab saw a doctor within a month.</p>
<p class="soft">They cited cost, travel and not knowing why it mattered. We found no equivalent figure for Pakistan, so measuring it is our first study.</p>
</div>
</div>
<p class="source">Chauhan et al., JMIR Formative Research 2025;9:e67047. Older adults, during COVID-19.</p>
''','''This is the slide I would like you to remember. In Indian Punjab, researchers ran AI eye screening and referred one hundred and fifty-nine people. The top row is everyone who went. Twenty-three.

The AI worked. Eighty-five percent of the patients it flagged still did not see a doctor. Their reasons were cost, travel, and not understanding why it mattered.

It was a small study of older adults during COVID, so I do not claim it is the Pakistani number. I could not find a Pakistani number, and that is the first thing I want to measure.''',cls="dark")

# 6 -------------------------------------------------------------- insight
slide("insight",'''
<h2 style="font-size:104px; line-height:1.08; letter-spacing:-4px; width:1600px">Finding the disease was solved in 2016. Reaching the patient is still open.</h2>
<p class="lead" style="width:1240px; margin-top:20px">Google’s model detected referable retinopathy at 90.3% sensitivity and 98.1% specificity ten years ago. A person with diabetes in Karachi is still unlikely to be screened.</p>
<p class="source">Gulshan et al., JAMA 2016;316(22):2402–2410. EyePACS-1, high-specificity operating point.</p>
''','''If you are thinking that Google already did this, you are right. They published it in 2016, and it was excellent.

Ten years later the patient at my counter is still not screened. So I built for the part that is still missing.''',cls="blue")

# 7 -------------------------------------------------------------- channel
M="JFMAMJJASOND"
def strip(y,fill,stroke): return "".join(f'<circle cx="{40+i*106}" cy="{y}" r="32" fill="{fill}" stroke="{stroke}" stroke-width="3"/>' for i in range(12))
mon="".join(f'<p class="lab" style="position:absolute; left:{360+i*106}px; top:0px; width:80px; text-align:center; margin:0; color:#4d5468">{m}</p>' for i,m in enumerate(M))
slide("channel",f'''
<h2>Patients already visit the pharmacy every month</h2>
<div style="position:relative; width:1664px; height:330px; margin-top:26px">
{mon}
<svg class="wipe" width="1246" height="270" viewBox="0 0 1246 270" aria-label="A year in months. The pharmacy row has twelve filled circles, one refill visit a month. The eye doctor row has twelve empty circles." style="position:absolute; left:360px; top:56px; width:1246px; height:270px">{strip(48,BLUE,BLUE)}{strip(196,"none","#9aa0b0")}</svg>
<div class="col" style="position:absolute; left:0px; top:66px; width:330px; gap:2px"><h3>Pharmacy</h3><p class="soft">Monthly refill</p></div>
<div class="col" style="position:absolute; left:0px; top:214px; width:330px; gap:2px"><h3>Eye doctor</h3><p class="soft">Often no visit at all</p></div>
</div>
<div class="row push" style="gap:80px">
<div class="col top grow"><p class="fig">40,000–80,000</p><p class="soft">pharmacies and medicine outlets in Pakistan</p></div>
<div class="col top grow"><p class="fig">About 3,500</p><p class="soft">ophthalmologists in Pakistan</p></div>
</div>
<p class="lead" style="width:1500px">The eye check joins a visit that already happens, with someone the patient knows.</p>
<p class="source">Outlet range: Business Recorder, contested; to be checked with DRAP. Monthly refill is the typical pattern.</p>
''','''This is why I start at the pharmacy. Someone on diabetes medicine comes to the counter about twelve times a year. The eye doctor row is empty for most of them.

We do not ask for a new appointment. We add a short check to one that already exists. For PharmEvo, this is also the network you already supply.

The outlet count is disputed in the sources, which is why I show a range.''')

# 8 ------------------------------------------------------------- solution
st=[("screen","Photograph","A lens on the phone captures the retina. Unreadable photos are refused.","App screen showing a retina photograph ready to be screened"),
    ("result","Grade","Two models read it on the phone, with no internet.","App screen showing the result Grade 3, severe, red and urgent"),
    ("plan","Plan","The case manager picks a clinic the patient can reach and afford.","App screen showing the case manager choosing LRBT Free Base Eye Hospital, Korangi"),
    ("registry","Follow up","The counter sees who is overdue and calls them.","App screen of the screening registry with one patient five days overdue for a call")]
slide("solution",'''
<h2>Nigahban runs the whole path, from photo to follow-up</h2>
<div style="display:flex; gap:52px">'''+"".join(f'''
<div class="col" style="width:377px; gap:10px">
{img(k,a,"width:350px; height:500px; object-position:top","shot")}
<h3 style="margin-top:14px">{i}. {t}</h3>
<p class="soft" style="font-size:26px">{p}</p>
</div>''' for i,(k,t,p,a) in enumerate(st,1))+'''
</div>
<p class="source">Screens from the working app, 25 December 2026. Test patient, held-out EyePACS photo.</p>
''','''This is the working app, and it covers the whole path. The pharmacist photographs the eye. Two models grade it on the phone. The case manager plans the referral. Then the registry tells the counter who has not gone yet.

If we have a minute, let me show you. I will turn the wifi off first.

Live demo: open the app, switch to airplane mode, load Grade 3, tap Screen this eye, then Open a case.''')

# 9 ---------------------------------------------------------------- agent
ag=[("Reads the risk","Grade 2 or 3 is unclear, so it plans for grade 3."),
    ("Picks a clinic","LRBT Korangi, where treatment is free, from a list of real hospitals."),
    ("Speaks Urdu","The phone reads the plan aloud, for patients who cannot read a slip."),
    ("Calls back","If the patient has not gone, it asks why and changes the plan.")]
cell=lambda t,p:f'<div class="col top" style="width:540px; gap:8px"><h3>{t}</h3><p class="soft">{p}</p></div>'
slide("agent",f'''
{img("handover","Patient screen in Urdu explaining what the photograph shows, what it means and what to do, with a Listen button","position:absolute; left:1408px; top:112px; width:384px; height:808px; object-position:top","shot")}
<h2 style="width:1160px">It plans around whatever would stop the patient going</h2>
<div class="panel" style="width:1140px; background:{BLUE}; border:1px solid {BLUE}; padding:32px 40px; gap:14px">
<p class="lab" style="color:#fbfbfa">What the pharmacist types</p>
<p style="font-size:38px; line-height:1.34; font-weight:500">“She says her eyes feel fine and she cannot travel alone, and a private clinic is out of reach.”</p>
</div>
<div class="row push" style="gap:56px">{cell(*ag[0])}{cell(*ag[1])}</div>
<div class="row" style="gap:56px">{cell(*ag[2])}{cell(*ag[3])}</div>
<p class="source" style="width:1200px">Offline it follows a written protocol. A language model can take over when connected.</p>
''','''Read what the pharmacist typed. She feels fine, she cannot travel alone, and she cannot pay a private clinic. A referral slip answers none of that.

Nigahban does. It assumes the worse of the two possible grades, chooses a free hospital, explains it aloud in Urdu, and schedules the call. If she has not gone, it changes the plan instead of repeating it.

To be exact about the AI: offline, this follows a written protocol on the device. When there is a connection, a language model can do the planning.''',cls="dark")

# 10 ---------------------------------------------------------------- film
slide("film",f'''
<h2>Every patient hears the same explanation, in Urdu</h2>
<div class="row" style="gap:56px; align-items:flex-start">
<img src="/_blob/447163442b1c06f466d9ba72c6e67da0" data-video="/_blob/ec82c5fb474e5710b7705c83d325cae1" data-video-sound="on" data-video-loop="off" data-video-start="click" alt="Nigahban patient explainer: a 49-second Urdu motion-graphics film. A retina photograph under a scan line sits beside a neural network; a badge reads OFFLINE and the clock reads 0.47 seconds. The film walks through the four steps — photograph, grade, referral plan, follow-up call — and closes on the Nigahban mascot waving." style="width:1120px; height:630px; object-fit:cover; border-radius:20px">
<div class="col" style="width:488px; gap:34px">
<div class="col top" style="gap:8px"><h3>49 seconds</h3><p class="soft">Played before the photo, so the patient knows what is about to happen.</p></div>
<div class="col top" style="gap:8px"><h3>Works on mute</h3><p class="soft">Urdu captions are part of the picture, for a noisy shop floor.</p></div>
<div class="col top" style="gap:8px"><h3>Works offline</h3><p class="soft">A 7.4 MB file kept on the phone.</p></div>
</div>
</div>
<p class="source">Click to play. The full transcript, in Urdu and English, is on the last slide.</p>
''','''Play it. Let it run, and do not talk over it.

Afterwards say one thing: a pharmacist with a queue cannot improvise an explanation of AI, so every counter plays the same one.

If time is short, skip this slide.''',cls="dark")

# 11 --------------------------------------------------------- uncertainty
Q=1-.7629526853561401
def panel(k,alt,title,pr,truth,verdict,why,col):
    rows=""
    for i,p in enumerate(pr):
        inn=p>=Q
        rows+=f'<p style="position:absolute; left:0px; top:{i*52}px; width:110px; font-size:24px; line-height:1.4; margin:0">Grade {i}</p>'
        rows+=f'<div class="wipe" style="position:absolute; left:120px; top:{i*52+2}px; width:{max(4,round(p*300))}px; height:30px; background:{col if inn else "#59627e"}; border-radius:4px"></div>'
        rows+=f'<p style="position:absolute; left:390px; top:{i*52}px; width:80px; text-align:right; font-size:24px; line-height:1.4; margin:0; font-weight:{600 if inn else 400}">{p*100:.0f}%</p>'
    line=f'<div style="position:absolute; left:{120+round(Q*300)}px; top:-10px; width:2px; height:268px; background:#fbfbfa"></div>'
    return f'''<div class="panel" style="width:816px; gap:26px; padding:34px 38px">
<p class="lab">{title}</p>
<div class="row" style="gap:36px; align-items:center">
{img(k,alt,"width:220px; height:220px","eye")}
<div style="position:relative; width:480px; height:258px">{rows}{line}</div>
</div>
<h3 style="font-size:38px; color:{col}">{verdict}</h3>
<p class="soft">{why}</p>
</div>'''
slide("uncertainty",f'''
<h2>When the model is unsure, the patient sees a doctor</h2>
<div class="row" style="gap:32px">
{panel("e0","Retina photograph of an eye graded 0 by the human grader","Eye A",[.6706,.1897,.1148,.0229,.002],0,"One grade left: go home","Only grade 0 clears the line, and the human grader agreed. Come back in 12 months.",LITE)}
{panel("miss","Retina photograph of an eye graded 2 by the human grader, which the model alone would have called grade 0","Eye B",[.3536,.2857,.2757,.0687,.0162],2,"Three grades left: see a doctor","Its best guess was grade 0. The human grader said 2, so the best guess alone would have missed it.","#f0a640")}
</div>
<p class="lead push" style="width:1640px">Any grade above the white line stays possible. The line is set so the true grade is kept 9 times in 10. On test eyes it was kept 89.3% of the time.</p>
<p class="source">Split conformal prediction, cut-off 23.7%. Both eyes are from the held-out test set.</p>
''','''This is the technical idea, and it is simple. The model does not give me one answer. It gives me every grade it cannot rule out.

Eye A: only grade zero is left, so the patient goes home. Eye B is a real mistake. The model's best guess was healthy, and it was wrong. But three grades were still possible, so our rule sends that patient to a doctor.

The method is called conformal prediction. We asked for ninety percent coverage and measured eighty-nine point three on eyes it had never seen.''',cls="dark")

# 12 ------------------------------------------------------------ workload
seq=["h"]*455+["m"]*23+["u"]*445+["r"]*77
colr=dict(h=BLUE,m=RED,u=AMBER,r=INK);d=[]
for i,k in enumerate(seq):
    c,r=i//20,i%20
    d.append(f'<circle cx="{11+c*22}" cy="{11+r*22}" r="8" fill="{colr[k]}"/>')
def leg(n,c,h,p): return f'''<div class="row" style="gap:22px; align-items:flex-start"><div style="width:26px; height:26px; border-radius:50%; background:{c}; margin-top:18px"></div><p class="fig" style="font-size:64px; width:126px; letter-spacing:-2px">{n}</p><div class="col" style="gap:2px; width:300px"><h3 style="font-size:28px">{h}</h3><p class="soft" style="font-size:24px; line-height:1.34">{p}</p></div></div>'''
slide("workload",f'''
<h2>Of 1,000 eyes screened, 478 can go home the same day</h2>
<div class="row" style="gap:62px; align-items:center; margin-top:8px">
{dots(1100,440,d,"One thousand dots, one per eye. 478 go home, including 23 whose disease was missed. 522 go to an ophthalmologist: 445 because the model is unsure and 77 because it is sure there is disease.")}
<div class="col" style="gap:22px; width:502px">
{leg(455,BLUE,"Home, correctly","Routine recall in 12 months")}
{leg(23,RED,"Home, but missed","Had disease that needed referral")}
{leg(445,AMBER,"To a doctor: unsure","More than one grade possible")}
{leg(77,INK,"To a doctor: sure","One grade, and it needs referral")}
</div>
</div>
<div class="row push" style="gap:64px">
<div class="col top grow"><h3>The counter rule</h3><p class="soft">Only a single grade of 0 or 1 goes home. An ophthalmologist reads every other eye.</p></div>
<div class="col top grow"><h3>By patient, with both eyes checked</h3><p class="soft">327 of 1,000 go home. Each ophthalmologist can cover about one and a half times as many patients.</p></div>
</div>
<p class="source">7,026 held-out EyePACS eyes, 19.6% referable; 719 patients with both eyes. Pakistani results may differ.</p>
''','''Every dot is an eye. Blue goes home. Amber goes to a doctor because the model is not sure. Black goes because it is sure there is disease. Red is what we got wrong: twenty-three in a thousand went home with disease that needed a referral.

I am showing you the red dots on purpose. Without screening, all of the people with disease go home.

A person has two eyes, and goes home only if both are clear. Counted that way, about a third of patients go home, and eleven in a thousand go home with missed disease. The other two thirds need a doctor, but nearly half of those need only their photographs read. So the same doctors can cover about one and a half times as many people.''')

# 13 ------------------------------------------------------------- results
roc=json.load(open(ROOT/"roc.json"));W=600
def path(v):
    pts=[(0,0)]+[(i/60,y) for i,y in enumerate(v)]
    return "M"+" L".join(f"{10+x*W:.1f} {10+(1-y)*W:.1f}" for x,y in pts)
grid="".join(f'<path d="M10 {10+W*k/4} H{10+W} M{10+W*k/4} 10 V{10+W}" stroke="{LINE}" stroke-width="1"/>' for k in range(5))
svg=f'<svg class="wipe" width="620" height="620" viewBox="0 0 620 620" aria-label="ROC curves on the held-out test set. Sight-threatening disease has an area of 0.961 and referable disease 0.911. The dashed diagonal is chance." style="position:absolute; left:70px; top:0px; width:620px; height:620px">{grid}<path d="M10 {10+W} L{10+W} 10" stroke="#8b91a2" stroke-width="2" stroke-dasharray="6 8" fill="none"/><path d="{path(roc["ref"])}" fill="none" stroke="{BLUE}" stroke-width="5" stroke-linejoin="round"/><path d="{path(roc["st"])}" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/></svg>'
def lb(x,y,w,t,st=""): return f'<p style="position:absolute; left:{x}px; top:{y}px; width:{w}px; margin:0; font-size:24px; line-height:1.25; {st}">{t}</p>'
def met(v,h,p): return f'<div class="row top" style="gap:34px; align-items:center; padding-top:20px"><p class="fig" style="font-size:76px; width:270px">{v}</p><div class="col" style="gap:4px; width:560px"><h3 style="font-size:29px">{h}</h3><p class="soft" style="font-size:25px">{p}</p></div></div>'
slide("results",f'''
<h2>In testing, it caught 96.5% of sight-threatening disease</h2>
<div class="row" style="gap:72px; margin-top:6px">
<div style="position:relative; width:700px; height:664px">
{svg}
{lb(-8,2,76,"100%","text-align:right; color:#4d5468; font-size:24px")}{lb(-8,596,76,"0%","text-align:right; color:#4d5468")}
{lb(80,630,300,"0% false alarms","color:#4d5468")}{lb(430,630,250,"100%","text-align:right; color:#4d5468")}
{lb(268,130,420,"Sight-threatening, AUC 0.961","font-weight:600; background:#f1f1ef; padding:2px 6px")}
{lb(268,176,420,"Referable, AUC 0.911",f"font-weight:600; color:{BLUE}; background:#f1f1ef; padding:2px 6px")}
{lb(96,560,300,"Disease caught ↑","color:#4d5468; background:#f1f1ef; padding:2px 6px")}
</div>
<div class="col" style="gap:20px; width:892px">
{met("96.5%","Severe eyes sent to a doctor","306 of 317 at grade 3 or 4")}
{met("88.3%","Referable eyes sent to a doctor","1,214 of 1,375, grade 2 or above")}
{met("56.5%","Non-referable eyes sent home","The cost of caution: the rest are extra referrals")}
{met("0.741","Agreement with human graders","Quadratic weighted kappa, five grades")}
</div>
</div>
<p class="source">7,026 held-out EyePACS eyes. On the 1,988 whose patient was never in training: AUC 0.911 and 0.942.</p>
''','''On seven thousand eyes it had never seen, the rule sent ninety-six and a half percent of sight-threatening disease to a doctor, and eighty-eight percent of everything that needed a referral.

The third number is the price. We send home fifty-six percent of the people who did not need a doctor, so the others get a visit they could have avoided. A false alarm costs a visit. A miss can cost an eye.

If asked whether the test is clean: the test eyes were never in training, but for most of them the same patient’s other eye was. On the one thousand nine hundred and eighty-eight eyes from patients the model never met, referable AUC is the same, zero point nine one one, and sight-threatening falls to zero point nine four two.

If asked for one operating point: at ninety percent specificity, sensitivity is seventy-five point nine percent.

If asked whether the rule is the best one: no. On this same test set, sending the same number of eyes by a plain risk cut-off caught ninety-three and a half percent of referable disease, against our eighty-eight. The cut-off was picked on the test eyes, so it needs its own check. Phase 1 compares the two and we use whichever wins.''')

# 14 ----------------------------------------------------------- landscape
slide("landscape",f'''
<h2>Many tools detect. We found none that follows up.</h2>
<table>
<tr><th style="width:27%">Tool</th><th style="width:27%">Where it runs</th><th style="width:20%">Sensitivity / specificity</th><th style="width:26%">Tested on</th></tr>
<tr><td><b>Remidio Medios</b>, India</td><td>Offline, on its phone camera</td><td>93.0% / 92.5%</td><td>Clinic patients, prospective</td></tr>
<tr><td><b>EyeArt</b>, USA</td><td>Online</td><td>95.5% / 85.0%</td><td>Multicentre trial, FDA cleared</td></tr>
<tr><td><b>IDx-DR</b>, USA</td><td>Clinic desktop camera</td><td>87% / 90%</td><td>Pivotal trial, FDA cleared</td></tr>
<tr><td><b>Bajwa et al.</b>, Hyderabad</td><td>Hospital research model</td><td>Research study</td><td>Pakistani hospital patients</td></tr>
<tr style="background:#dfe6fb"><td><b>Nigahban</b></td><td>Offline, in any phone browser</td><td>75.9% / 90.0%</td><td>Held-out US images only</td></tr>
</table>
<div class="row push">
<div class="col top grow"><h3>Plans the referral</h3><p class="soft">Clinic, cost, escort and a letter, built around what the patient says.</p></div>
<div class="col top grow"><h3>Chases the visit</h3><p class="soft">Dated calls, and a completion rate for every counter.</p></div>
<div class="col top grow"><h3>Made for this counter</h3><p class="soft">Spoken Urdu, free-hospital routing and no per-scan fee.</p></div>
</div>
<p class="source">Referable or more-than-mild disease. Different studies and patients, so read across with care.</p>
''','''I want to be straight about competitors. Remidio in India already runs offline on a phone, and it detects better than my model does today. EyeArt and IDx-DR are FDA cleared. There is good Pakistani research from Hyderabad too.

So I am not selling a better detector. I looked for a product that plans the referral around the patient and then chases it, and I did not find one. That is the gap.

It also means the detector is replaceable. If a partner brings a better one, the rest of Nigahban still works.''')

# 15 -------------------------------------------------------------- safety
slide("safety",'''
<h2>What we have not proven yet, and how we will</h2>
<table>
<tr><th style="width:24%">Open question</th><th style="width:40%">Where we stand</th><th style="width:36%">How we close it</th></tr>
<tr><td><b>Pakistani eyes</b></td><td>Trained on US and Chinese photographs. Never tested on Pakistani patients.</td><td>Phase 1: about 5,000 local images with ICCBS</td></tr>
<tr><td><b>Phone photographs</b></td><td>Test images came from clinic cameras. A phone lens is harder to use.</td><td>Phase 1: phone and clinic camera on the same eyes</td></tr>
<tr><td><b>Missed disease</b></td><td>23 in 1,000 eyes went home needing a referral. 11 of 317 severe cases were missed.</td><td>At the same workload a plain risk cut-off caught 93.5% of referable eyes, against 88.3%. Test both locally.</td></tr>
<tr><td><b>Legal status</b></td><td>A research prototype. Not registered with DRAP.</td><td>Ethics approval first, then DRAP registration</td></tr>
</table>
<div class="row push">
<div class="col top grow"><h3>It refuses bad photos</h3><p class="soft">Dark or blurred images get “retake”, never a grade.</p></div>
<div class="col top grow"><h3>Photos stay on the phone</h3><p class="soft">No upload and no account.</p></div>
<div class="col top grow"><h3>A doctor decides treatment</h3><p class="soft">Nigahban sorts and refers. It does not diagnose.</p></div>
</div>
''','''You will be thinking about the weaknesses, so here they are.

It has never seen a Pakistani eye. The test photographs came from clinic cameras, and a phone lens is harder. It misses some disease, and a simpler cut-off caught more in our own test, so Phase 1 compares both rules. And it is a prototype, not a registered device.

Phase 1 exists to answer the first three. Until it does, nobody should be treated on the strength of this tool, and I would say no if someone asked me to.''')

# 16 ------------------------------------------------------------ business
sc=1180/5000
slide("business",f'''
<h2>A screen could cost a tenth of a private eye exam</h2>
<div style="position:relative; width:1664px; height:262px; margin-top:10px">
<div class="col" style="position:absolute; left:0px; top:6px; width:360px; gap:0px"><h3>Nigahban</h3><p class="soft">At the counter</p></div>
<div class="col" style="position:absolute; left:0px; top:112px; width:360px; gap:0px"><h3>Private clinic</h3><p class="soft">Retinal exam</p></div>
<div class="wipe" style="position:absolute; left:{400+200*sc:.0f}px; top:14px; width:{100*sc:.0f}px; height:58px; background:{BLUE}; border-radius:6px"></div>
<p class="lead" style="position:absolute; left:{400+300*sc+22:.0f}px; top:18px; width:500px; font-weight:600; margin:0">PKR 200–300</p>
<div class="wipe" style="position:absolute; left:{400+2000*sc:.0f}px; top:120px; width:{3000*sc:.0f}px; height:58px; background:#7c8398; border-radius:6px"></div>
<p class="lead" style="position:absolute; left:{400+2000*sc-340:.0f}px; top:124px; width:320px; text-align:right; font-weight:600; margin:0">PKR 2,000–5,000</p>
<div style="position:absolute; left:400px; top:206px; width:1180px; height:2px; background:{INK}"></div>
<p class="soft" style="position:absolute; left:400px; top:218px; width:120px; font-size:24px; margin:0">PKR 0</p>
<p class="soft" style="position:absolute; left:1460px; top:218px; width:120px; font-size:24px; text-align:right; margin:0">5,000</p>
</div>
<div class="row push">
<div class="col top grow"><p class="lab">First</p><h3>Sponsored screening</h3><p class="soft">A diabetes-care company funds it as a patient-support programme.</p></div>
<div class="col top grow"><p class="lab">Next</p><h3>Patient-paid screens</h3><p class="soft">The pharmacy keeps a share, so the counter has a reason to offer it.</p></div>
<div class="col top grow"><p class="lab">Later</p><h3>National registry</h3><p class="soft">Consented, de-identified data for the health ministry and researchers.</p></div>
</div>
<div class="panel" style="flex-direction:row; align-items:center; gap:34px; padding:26px 36px"><p class="fig" style="font-size:60px; width:470px; letter-spacing:-2px">PKR 8.6 billion</p><p class="soft" style="width:1040px">a year if every adult with diabetes had one PKR 250 screen. This is the ceiling, not a forecast.</p></div>
<p class="source">Prices are planning assumptions, to be tested in the pilot. 34.5M × PKR 250.</p>
''','''The model runs on the phone, so there is no server bill for each scan. That lets a screen cost two to three hundred rupees, against two to five thousand for a private exam. These are planning prices and the pilot will test them.

The first customer is a sponsor. A company with a diabetes portfolio pays for screening as patient support. Patient payment comes next. The registry is the long-term value.

PKR 8.6 billion is every adult with diabetes screened once a year at 250 rupees. It is a ceiling. The pilot will tell us how much of it is real.''')

# 17 ------------------------------------------------------------- roadmap
mx=lambda m:round(m*43.5)
def rr(ph,what,bar,gate,gx,gw,gc=INK):
    return f'''<div class="row top" style="gap:44px; padding-top:16px; height:94px"><div class="col" style="width:576px; gap:4px"><h3>{ph}</h3><p class="soft" style="font-size:25px; line-height:1.34">{what}</p></div><div style="position:relative; width:1044px; height:88px">{bar}<p style="position:absolute; left:{gx}px; top:10px; width:{gw}px; font-size:25px; line-height:1.34; margin:0; color:{gc}">{gate}</p></div></div>'''
bar=lambda a,b,c:f'<div class="wipe" style="position:absolute; left:{mx(a)}px; top:2px; width:{mx(b)-mx(a)}px; height:80px; background:{c}; border-radius:10px"></div>'
ax="".join(f'<p class="lab" style="position:absolute; left:{min(mx(m),1044-150)}px; top:0px; width:150px; margin:0; color:#4d5468; text-align:{"right" if m==24 else "left"}">{t}</p>' for m,t in [(0,"Today"),(6,"Month 6"),(12,"Month 12"),(24,"Month 24")])
slide("roadmap",f'''
<h2>A 24-month plan from prototype to registered device</h2>
<div class="col" style="gap:14px">
<div style="position:relative; width:1664px; height:34px"><div style="position:absolute; left:620px; top:0px; width:1044px; height:34px">{ax}</div></div>
{rr("Built","Two models, case manager and registry",f'<div style="position:absolute; left:0px; top:4px; width:16px; height:80px; background:{INK}; border-radius:6px"></div>',"Working today, with public code and results",36,900)}
{rr("Phase 1: Validate","About 5,000 Pakistani images with ICCBS",bar(0,6,BLUE),"Pass: local sensitivity and specificity published, plus the first Pakistani referral-attendance figure",mx(6)+24,740)}
{rr("Phase 2: Pilot","50 pharmacy counters in Karachi",bar(6,12,BLUE),"Pass: more patients reach a doctor than with a paper slip, in a randomised trial",mx(12)+24,496)}
{rr("Phase 3: Scale","DRAP registration and provincial roll-out",bar(12,24,BLUE),"Pass: patients treated before they lose sight",mx(12)+26,470,"#fbfbfa")}
</div>
<p class="lead push" style="width:1560px">Phase 2 compares Nigahban with the paper slip pharmacies use now. If it does not win, we stop and fix it before scaling.</p>
''','''Everything in the first row exists today. Phase 1 is six months of validation with ICCBS. Phase 2 puts it on fifty counters in Karachi. Phase 3 is DRAP registration and roll-out.

The one I care about most is Phase 2. It is a randomised comparison against a paper slip. If we cannot beat a piece of paper, we should find that out at fifty counters and not at five thousand.

It also gives ICCBS a trial worth publishing.''')

# 18 ---------------------------------------------------------------- team
def cv(a,b,c): return f'<div class="row top" style="gap:30px; padding-top:18px"><p class="lab" style="width:190px; padding-top:4px">{a}</p><div class="col" style="gap:2px; width:760px"><h3 style="font-size:30px">{b}</h3><p class="soft" style="font-size:26px">{c}</p></div></div>'
slide("team",f'''
<h2>Built by a pharmacy graduate who also ships software</h2>
<div class="row" style="gap:84px; flex:1">
<div class="col" style="width:980px; gap:27px">
{cv("Pharmacy","Pharm.D, FUUAST Karachi, 2026","Council registration applied for")}
{cv("Clinical","Patel and Naimat Begum Hospitals","Clinical pharmacist intern, 2023 to 2025")}
{cv("Regulatory","Provisional Drug Testing Laboratory","Regulatory and forensic intern, 2025")}
{cv("Industry","PharmEvo, Cardio Division","Marketing intern, 2026")}
{cv("Leadership","President, FUUAST Pharmacy Society","60+ volunteers, and 127+ students trained free")}
</div>
<div class="col" style="width:600px; gap:28px">
<div class="row" style="gap:40px">
<div class="col grow" style="gap:8px"><p class="fig" style="color:{LITE}">11</p><p class="soft">products built</p></div>
<div class="col grow" style="gap:8px"><p class="fig" style="color:{LITE}">7</p><p class="soft">of them in health</p></div>
</div>
<div class="panel" style="gap:22px; margin-top:12px">
<p class="lab">Two co-founder seats open</p>
<div class="col" style="gap:6px"><h3>Ophthalmologist</h3><p class="soft">To own clinical governance and the Phase 1 study</p></div>
<div class="col" style="gap:6px"><h3>Hardware engineer</h3><p class="soft">To own the phone lens and photo quality</p></div>
</div>
</div>
</div>
<p class="source">Dr Uzair Ahmad, Pharm.D. uzair-portfolio-murex.vercel.app</p>
''','''I am a Pharm.D graduate, and I built all of this myself: the models, the app and the case manager. I have stood at a hospital dispensing counter, worked in a drug-testing lab, and this summer I was in PharmEvo's Cardio Division, so I have seen how a field programme runs.

I also know what I am missing. I need an ophthalmologist to own the clinical side and an engineer to own the lens. If you know either of them, please introduce us today.''',cls="dark")

# 19 ----------------------------------------------------------------- ask
def ask(a,h,p): return f'<div class="panel" style="width:816px; gap:12px; padding:34px 38px"><p class="lab">{a}</p><h3 style="font-size:38px">{h}</h3><p class="soft">{p}</p></div>'
slide("ask",f'''
<h2>What we need to start Phase 1</h2>
<div class="row" style="gap:32px">{ask("From ICCBS","Images and ethics review","Incubation, access to retinal imaging, and an ethics route for the Pakistani validation study")}{ask("From PharmEvo","Fifty pharmacy counters","Introductions to pilot pharmacies, and a patient-support programme to run the screening inside")}</div>
<div class="row" style="gap:32px">{ask("Funding","Six months of validation","Image collection at partner clinics, and lenses for the first fifty counters")}{ask("People","Two co-founders","An ophthalmologist for clinical governance, and a hardware engineer for the lens")}</div>
<div class="row push" style="gap:60px; align-items:center">
<p class="ur" lang="ur" style="font-size:72px; line-height:1.6; width:210px; color:{LITE}">نگہبان</p>
<p class="lead" style="width:1240px">Nigahban means guardian. Help us make sure the next patient we find is a patient who gets treated.</p>
</div>
<p class="source">Dr Uzair Ahmad, Pharm.D. uzair-portfolio-murex.vercel.app. github.com/ua6546830-ai/nigahban</p>
''','''Four things. From ICCBS, retinal images and an ethics route. From PharmEvo, fifty counters. Funding for six months of validation. And two people.

With those, in six months I can stand here and tell you how this works on Pakistani eyes, and how many Pakistani patients actually reach a doctor. Nobody can tell you that today.

Nigahban means guardian. Thank you.''',cls="dark")

# ------------------------------------------------------------- appendix
slide("triage",f'''
<p class="lab">Appendix</p>
<h2>What the pharmacist does at each grade</h2>
<table>
<tr><th style="width:12%">Grade</th><th style="width:28%">Meaning</th><th style="width:18%">Urgency</th><th style="width:26%">At the counter</th><th style="width:16%">See a doctor</th></tr>
<tr><td><b>0</b></td><td>No retinopathy</td><td>Routine</td><td>Log it, remind, rescreen</td><td>In 12 months</td></tr>
<tr><td><b>1</b></td><td>Mild</td><td>Routine</td><td>Log it, remind, rescreen</td><td>In 12 months</td></tr>
<tr><td><b>2</b></td><td>Moderate</td><td>Referable</td><td>Referral to a named clinic</td><td>4 to 8 weeks</td></tr>
<tr><td><b>3</b></td><td>Severe</td><td>Urgent</td><td>Referral, and phone the clinic</td><td>Within 2 weeks</td></tr>
<tr><td><b>4</b></td><td>Proliferative</td><td>Urgent</td><td>Referral, and phone the clinic</td><td>Within 2 weeks</td></tr>
<tr><td><b>Unsure</b></td><td>More than one grade possible</td><td>Highest possible</td><td>An ophthalmologist reads the photo</td><td>By the worst grade</td></tr>
<tr><td><b>None</b></td><td>Photo not readable</td><td>Retake</td><td>Photograph again, then refer</td><td>Same visit</td></tr>
</table>
<p class="source">Grade 2 and above is “referable retinopathy”, the usual international screening threshold.</p>
''','''Backup slide for the question: what does the pharmacist actually do with the result?

The two rows to point at are the last two. When it is unsure, we act on the worst grade it could be. When the photo is unreadable, we do not guess.''')

def bx(t,h,p): return f'<div class="panel" style="width:360px; padding:28px 28px"><p class="lab">{t}</p><h3 style="font-size:29px">{h}</h3><p class="soft" style="font-size:25px">{p}</p></div>'
ar=f'<x-shape kind="arrow-right" style="width:44px; height:24px; background:{BLUE}"></x-shape>'
slide("pipeline",f'''
<p class="lab">Appendix</p>
<h2>How the model works</h2>
<div style="display:flex; align-items:center; gap:30px">
{bx("Check","Is it readable?","Focus, light and coverage are measured before any grading.")}{ar}
{bx("Grade","Severity, 0 to 4","MobileNetV3, 4.2M parameters, trained on EyePACS.")}{ar}
{bx("Look wider","Five more diseases","Second model, trained on ODIR-5K. AUC 0.878.")}{ar}
{bx("Decide","Which grades remain","Conformal prediction at a 90% coverage target.")}
</div>
<table style="font-size:25px">
<tr><th style="width:30%">Choice</th><th style="width:70%">Reason</th></tr>
<tr><td><b>A small model</b></td><td>17 MB, so it runs in a phone browser. Twice as fast as EfficientNet-B0 here.</td></tr>
<tr><td><b>Four views of each eye</b></td><td>Averaging flipped copies raised single-grade answers from 49.3% to 55.5% of eyes.</td></tr>
<tr><td><b>Ordered grades</b></td><td>Mistaking grade 3 for 0 is penalised more than mistaking it for 4.</td></tr>
<tr><td><b>Image only</b></td><td>Age and sex raise the score, but let the model guess without looking at the retina.</td></tr>
</table>
<p class="source">The ocular model is weaker: macro F1 0.551 on 1,158 eyes. It supports the grade and does not decide the referral.</p>
''','''Backup slide for a technical judge.

If asked why not a bigger model: the constraint is a mid-range phone with no internet. A model that needs a server does not solve this problem.

If asked about the second model: it is a supporting signal, and it is weaker. I would not refer someone on it alone.''')

refs=[("IDF Diabetes Atlas, 11th edition, 2025.","Pakistan: 31.4%, 34.5M, 70.2M by 2050"),
("Mumtaz et al. Pak J Med Sci, 2018.","Retinopathy 28.8%, sight-threatening 8.6%"),
("Chauhan et al. JMIR Form Res 2025;9:e67047.","23 of 159 referred patients attended"),
("Gulshan et al. JAMA 2016;316(22):2402–2410.","Google’s model: 90.3% and 98.1%"),
("Sosale et al. BMJ Open Diabetes Res Care, 2020.","Medios offline AI: 93.0% and 92.5%"),
("EyeArt prospective multicentre trial.","95.5% and 85.0%, more than mild disease"),
("IDx-DR pivotal trial.","87% and 90%, more than mild disease"),
("Bajwa et al. Diagnostics 2023;13(3):393.","Pakistani study at SIOVS, Hyderabad")]
rf=lambda L:"".join(f'<div class="col top" style="gap:2px; padding-top:12px"><p style="font-size:26px; font-weight:600">{a}</p><p class="soft" style="font-size:25px">{b}</p></div>' for a,b in L)
slide("sources",f'''
<p class="lab">Appendix</p>
<h2>Sources, and how to check our numbers</h2>
<div class="row" style="gap:64px"><div class="col grow" style="gap:18px">{rf(refs[:4])}</div><div class="col grow" style="gap:18px">{rf(refs[4:])}</div></div>
<div class="panel push" style="gap:10px"><h3>Our own results can be rerun</h3><p class="soft">Test data: EyePACS, 7,026 eyes, and ODIR-5K, 1,158 eyes. The counter rule is computed by src/workload.py and the model metrics by src/finalize.py, at github.com/ua6546830-ai/nigahban.</p></div>
''','''Backup slide. Leave it in the version you send.

If a judge asks where a number came from, it is here. If they ask about ours, the code is public and they can run it.''')

lines=[("0:01","ذیابیطس آنکھ کی روشنی خاموشی سے لے جاتی ہے۔","Diabetes takes your sight away in silence."),
("0:05","درد نہیں ہوتا، اس لیے پتہ تب چلتا ہے جب دیر ہو چکی ہوتی ہے۔","There is no pain, so it is found only once it is already late."),
("0:11","نگہبان یہ جانچ آپ کے محلے کے میڈیکل اسٹور پر کرتا ہے۔","Nigahban runs this check at the medical store in your own neighbourhood."),
("0:17","پہلا قدم۔ فارماسسٹ ایک چھوٹے لینس سے آپ کی آنکھ کی تصویر لیتا ہے۔","Step one. The pharmacist photographs your eye with a small clip-on lens."),
("0:23","دوسرا قدم۔ تصویر اسی فون کے اندر جانچی جاتی ہے۔ ایک سیکنڈ میں، انٹرنیٹ کے بغیر۔","Step two. The photograph is graded inside that same phone, in one second, with no internet."),
("0:31","تیسرا قدم۔ اگر خطرہ ہو تو آپ کو ہسپتال کا نام، اس کا خرچ، اور ڈاکٹر کے نام خط ملتا ہے۔","Step three. If there is risk, you get the hospital’s name, what it will cost, and a letter addressed to the doctor."),
("0:38","چوتھا قدم۔ فارماسسٹ فون کر کے پوچھتا ہے کہ آپ گئے یا نہیں۔","Step four. The pharmacist telephones to ask whether you went."),
("0:44","نگہبان۔ آنکھوں کی حفاظت، آپ کے اپنے محلے میں۔","Nigahban. Protecting sight, in your own neighbourhood.")]
slide("film-script",'''
<p class="lab">Appendix</p>
<h2 style="font-size:48px">What the film says</h2>
<div class="col" style="gap:0px">'''+"".join(f'''
<div style="display:flex; gap:32px; align-items:center; border-top:1px solid #b9bcc4; height:81px"><p class="lab" style="width:80px">{t}</p><p style="font-size:24px; line-height:1.32; width:690px">{e}</p><p class="ur" lang="ur" style="font-size:24px; width:830px">{u}</p></div>''' for t,u,e in lines)+'''
</div>
<p class="source">Runtime 49.2 seconds. Urdu voice: Meta MMS-TTS. The English is a translation.</p>
''','''This is here so the film can be read without playing it. Do not present it. Leave it in the version you send.''',style="gap:18px")

ORDER="cover scale blindness why-fails real-failure insight channel solution agent film uncertainty workload results landscape safety business roadmap team ask triage pipeline sources film-script".split()
assert set(ORDER)==set(out),set(ORDER)^set(out)
for f in os.listdir(R+"/slides"):
    if f[:-5] not in out: os.remove(R+"/slides/"+f); print("dropped",f)
for k,v in out.items(): open(f"{R}/slides/{k}.html","w").write(v)
J=json.load(open(R+"/deck.json"))
J["order"]=ORDER
J["sections"]={"s1":{"description":"One in three adults has diabetes, their eyes go unchecked, and most who are referred never go.","start":"cover"},
"s2":{"description":"Detection is solved; reaching the patient is the open problem, and the pharmacy is where to do it.","start":"insight"},
"s3":{"description":"What Nigahban does at the counter, from photo to follow-up.","start":"solution"},
"s4":{"description":"What the tests show, who else is in the field, and what is still unproven.","start":"uncertainty"},
"s5":{"description":"How it earns, the 24-month plan, who is building it and what we need.","start":"business"},
"s6":{"description":"Appendix: protocol, model, sources and the film transcript.","start":"triage"}}
H="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap"
J["faces"]={"poppins":{"family":"Poppins","href":H},"inter":{"family":"Inter","href":H},"jetbrains-mono":{"family":"JetBrains Mono","href":H},"noto-nastaliq-urdu":J["faces"]["noto-nastaliq-urdu"]}
json.dump(J,open(R+"/deck.json","w"),indent=2,ensure_ascii=False)
print(len(ORDER),"slides",sum(len(v) for v in out.values()),"bytes")
