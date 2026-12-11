# Nigahban — distribution pack

Three assets, written to be posted as they are. Every figure in them already
survived a source check in the pitch deck; nothing is rounded up for a nicer
headline, and no claim is made about the model's own accuracy until the final
test numbers land.

| # | Asset | File | Format | For |
|---|-------|------|--------|-----|
| 1 | Reel — *One in three* | `out/nigahban-reel-01-one-in-three.mp4` | 1080×1920, 22.0 s, H.264 + AAC | Instagram Reels, LinkedIn video |
| 2 | Reel — *The slip of paper* | `out/nigahban-reel-02-the-referral.mp4` | 1080×1920, 24.0 s, H.264 + AAC | LinkedIn video, Instagram Reels |
| 3 | Carousel — *Ninety seconds at the counter* | `out/carousel-02/01…08-*.png` | 8 × 1080×1350 PNG | Instagram carousel, LinkedIn document |

Captions below are copy-paste ready and have been run through the Instagram
caption linter (`VERDICT READY` on all three). Nothing is posted for you.

---

## 1 · Reel — "One in three"

**The cut.** 34,500,000 counting up → seven-in-ten dot field emptying → a
retina under the scan line with the network firing beside it, 0.47 s, NO
INTERNET → four offline facts → the end card. Muted-first: every claim is on
screen as type, so it works with the sound off.

### Instagram caption

> Comment OFFLINE for the build notes: a diabetic retinopathy screening tool that grades an eye in 0.47s.
>
> Pakistan has the highest rate of diabetes on earth: 34.5 million adults, roughly one in three. In Pakistani clinic studies, more than seven in ten of them had never had a retinal exam.
>
> Diabetic retinopathy is painless until it is permanent. Nothing hurts during the years when treatment still works, and there are about 15 ophthalmologists per million people to catch it.
>
> So diabetic retinopathy screening has to go where the patient already is. This is offline AI: it runs at the pharmacy counter, on the pharmacist's own phone, with the internet switched off. 17 MB of model. Under half a second. Nothing uploaded, nothing stored on a server.
>
> It also does the part everybody skips: the named clinic, what the visit costs, the letter, and the call ten days later to ask whether you went.
>
> Final-year Pharm.D, building this solo in Karachi for HealthaCon 2027.
>
> \#DiabeticRetinopathy #DigitalHealthPakistan #PharmacyPractice #EdgeAI #HealthaCon2027

```
CAPTION READY
job:        A — the reel carries the hook
visible:    103 of 125 characters used before the cut
ask:        one, comment OFFLINE
hashtags:   5 (Instagram's cap since 18 Dec 2025)
search:     "diabetic retinopathy screening" line 1, "pharmacy counter" and "offline AI" line 4
linter:     READY
```

**First comment** (captions are not clickable, so the link goes here):
> Build notes, the live demo and the full deck: uzair-portfolio-murex.vercel.app

### LinkedIn post

> Pakistan has the highest rate of diabetes on earth. 34.5 million adults — roughly one in three.
>
> In Pakistani clinic-based studies, more than seven in ten of them have never had a retinal exam. Not a late one. Not a bad one. None.
>
> Diabetic retinopathy is the reason that matters. It is painless right through the stages where laser and anti-VEGF still work, and by the time vision goes, nothing gives it back. There are about 15 ophthalmologists per million people in the country, and no national screening guideline from either the Pakistan Diabetic Association or the Ophthalmological Society of Pakistan.
>
> So I stopped designing for a clinic.
>
> Nigahban grades a retina photograph at the pharmacy counter, on the pharmacist's own phone, with the network switched off. 17 MB of model, cached once. About half a second per eye. Nothing is uploaded, which means there is no per-scan cost and no reason for load-shedding or a dead zone to stop a queue.
>
> The 22 seconds attached show it running.
>
> I am a final-year Pharm.D building this alone in Karachi, for HealthaCon 2027. I am looking for two people: an ophthalmologist to own clinical governance, and an engineer to own the mobile capture rig.
>
> If that is you, or you know them, my inbox is open.
>
> \#DigitalHealth #Pakistan #DiabeticRetinopathy

*Posting notes.* Upload the MP4 natively — LinkedIn throttles outbound links
in the post body, so keep the portfolio URL in the first comment there too.
Best window for a Karachi healthcare audience is Tue–Thu, 09:00–11:00 PKT.

### Alt text

> A 22-second vertical motion-graphics film. A counter runs up to 34,500,000 over the words "adults in Pakistan are living with diabetes"; a grid of a hundred dots empties until only 29 are lit; a retina photograph is scanned inside a blue capture frame beside a firing neural network, labelled 0.47 seconds and NO INTERNET; four cards read 17 MB, Rs 0, 90%, 80k; the film closes on the Nigahban wordmark, the Urdu نگہبان and a waving pharmacist mascot.

---

## 2 · Reel — "The slip of paper"

**The cut.** "Every eye-screening model ends in the same place / A number on a
screen" → a white paper board where the pathway Screened → Slip → Home →
Treated breaks at the last link → the agent's five tool calls printing out,
then the referral card → "Not accuracy. Referral completion rate." → the end
card. This is the strategic one: lead with it on LinkedIn.

### Instagram caption

> Comment SLIP for the referral protocol behind this: 5 grades, 5 actions, 1 table.
>
> Every retinal AI paper I have read ends in the same place. A number on a screen.
>
> The algorithm was solved in 2016. Google's model hit 90.3% sensitivity and 98.1% specificity in JAMA that year. A decade later a person with diabetes in Karachi still is not screened, so the missing piece was never intelligence.
>
> It is the referral. Research on AI-enabled diabetic retinopathy screening in South Asia reports referral adherence as suboptimal, driven by knowledge, logistics and health-system friction, not by missed diagnoses. No Pakistani figure has ever been published.
>
> So the thing I built is not a better detector. It is the step after the number: an AI agent that names the clinic, estimates what the visit costs, writes the letter in Urdu and English, and schedules the pharmacist's call for day ten.
>
> The metric is not accuracy. It is referral completion rate, measured against a paper slip, randomised.
>
> Final-year Pharm.D, Karachi. Built for HealthaCon 2027.
>
> \#DiabeticRetinopathy #HealthTech #DigitalHealthPakistan #AIinHealthcare #HealthaCon2027

```
CAPTION READY
job:        A — the reel carries the hook
visible:    81 of 125 characters used before the cut
ask:        one, comment SLIP
hashtags:   5
search:     "diabetic retinopathy screening" and "referral adherence" line 4, "AI agent" line 5
linter:     READY
```

### LinkedIn post

> The algorithm was solved in 2016.
>
> Google published a retinal model in JAMA that year: 90.3% sensitivity, 98.1% specificity for referable diabetic retinopathy. A decade on, a person with diabetes in Karachi is still not screened.
>
> That gap is not an accuracy problem, and I think a lot of us have been solving the wrong half of it.
>
> Screening camps in Pakistan do run. The patient is photographed, handed a referral slip, told to see an eye doctor, and goes home. That is where the pathway ends. Research on AI-enabled retinopathy screening in South Asia reports referral adherence as suboptimal — driven by knowledge gaps, logistics and health-system friction, not by missed diagnoses. And nobody has published what the Pakistani number actually is.
>
> A number that has never been collected cannot be improved.
>
> So Nigahban's novel part is not the detector. It is the agent that runs after it: it reads the grade and its conformal set, finds the nearest retina service, estimates what the first visit costs, writes the letter in Urdu for the patient and English for the doctor, and puts a pharmacist call-back on day ten.
>
> The number we will report is referral completion rate, measured against a paper slip, randomised. If the agent does not beat paper, that deserves publishing too.
>
> What would you want to see measured before you would trust a pathway like this in your own clinic?
>
> \#DigitalHealth #AIinHealthcare #Ophthalmology

### Alt text

> A 24-second vertical motion-graphics film. White type on near-black reads "Every eye-screening model ends in the same place — a number on a screen". A pale board then shows a four-step pathway, Screened, Given a slip, Goes home, Treated, with the final link drawn as a broken red dash. Five tool calls print one by one — read_result, find_clinic, estimate_cost, write_letter, schedule_callback — and a white referral card appears reading Urgent within 2 weeks, a named clinic 4.2 km away, Rs 1,800, call on day 10. It ends on "Not accuracy. Referral completion rate." and the Nigahban wordmark.

---

## 3 · Carousel — "Ninety seconds at the counter"

Eight boards, 1080×1350. Post as an Instagram carousel and as a LinkedIn
document (LinkedIn will accept the same PNGs; it reads board 1 as the cover).

| Board | What is on it |
|-------|---------------|
| 1 | Cover — "Ninety seconds at the counter", mascot |
| 2 | The denominator — 34.5M / >70% / 15 per million |
| 3 | Why a pharmacy — 80k outlets vs 3,500 ophthalmologists, 12 refills a year |
| 4 | Step one — the photograph, and the app refusing a bad one |
| 5 | Step two — graded offline: 17 MB, 0.47 s, 90% conformal coverage |
| 6 | Step three — the referral card, not a slip of paper |
| 7 | The metric — referral completion rate |
| 8 | Close — Nigahban / نگہبان / guardian, and the save prompt |

### Instagram caption

> A pharmacist in Karachi sees a diabetic patient 12 times a year. An eye doctor sees them never.
>
> That ratio is the whole idea. Pakistan has about 80,000 pharmacies and medicine outlets, and roughly 3,500 ophthalmologists. Someone collecting a diabetes refill walks past a counter every month.
>
> So the diabetic retinopathy screening goes on the pharmacy counter, not in a clinic. Ninety seconds, start to finish.
>
> A clip-on lens over the pharmacy phone, and an app that refuses a bad photograph instead of guessing at it.
>
> The grade, with the internet switched off. 17 MB of model, 0.47 seconds, and a conformal prediction layer that returns a set of grades holding the true one at a stated rate, rather than a confident number with nothing behind it.
>
> Then the part everybody skips: the named clinic, what the first visit costs, a letter in Urdu and English, and the pharmacist's follow-up call on day ten.
>
> Accuracy is not the number that decides whether somebody keeps their sight. Referral completion rate is, and nobody in Pakistan has published one yet.
>
> Save this if you work anywhere near diabetes care.
>
> \#DiabeticRetinopathy #PharmacyPractice #DigitalHealthPakistan #EdgeAI #HealthaCon2027

```
CAPTION READY
job:        B — the cover opens the loop, so line 1 is the hook
visible:    95 of 125 characters used before the cut
ask:        one, save this
hashtags:   5
search:     "pharmacy counter" line 3, "diabetic retinopathy screening" line 3, "referral completion rate" line 7
linter:     READY
```

### LinkedIn post

> A pharmacist in Karachi sees a patient with diabetes about twelve times a year. An ophthalmologist sees them roughly never.
>
> Pakistan has somewhere between 40,000 and 80,000 pharmacies and medicine outlets, and about 3,500 ophthalmologists for 240 million people. Diabetic retinopathy screening has been designed around the scarce resource for a decade, which is why so little of it happens.
>
> Attached is the ninety seconds I think it should look like instead.
>
> A condensing lens held over the pharmacy phone. An app that refuses an unreadable photograph rather than guessing at it. A grade produced on the device with the network off — 17 MB, under half a second — and a conformal prediction layer that returns a set of grades holding the true one at a stated rate, so the deferral rule to a specialist has a proof behind it instead of a threshold somebody picked.
>
> Then the step that normally does not exist: a named clinic, the cost of the first visit, a letter in Urdu and English, and a pharmacist's call on day ten.
>
> The pharmacy count is contested in the sources, and we will verify it against the DRAP registry in phase one. Everything else here is already referenced in the deck.
>
> Is there a reason the counter is the wrong place for this that I am not seeing? I would rather hear it now than after the pilot.
>
> \#DigitalHealth #Pharmacy #Pakistan #AIinHealthcare

### Alt text, board by board

1. Dark board. "Ninety seconds at the counter" in heavy white type with "counter" in blue italic; a 3D pharmacist mascot in a lab coat stands at the right.
2. Pale board. "One adult in three", then three rows: 34.5M adults in Pakistan living with diabetes; more than 70% never had a retinal exam; 15 ophthalmologists per million people.
3. Dark board. "She sees a pharmacist monthly and an eye doctor never", with 80k pharmacies against 3,500 ophthalmologists, and 12 refills a year.
4. Pale board. "The photograph" — three numbered points: a clip-on lens rather than a fundus camera; the app refuses a bad photograph; refusing to grade is a feature.
5. Dark board. "Graded with the internet off" — 17 MB cached once, 0.47 seconds, 90% conformal coverage.
6. Pale board. "Not a slip of paper. A plan." A white referral card reads Red within 2 weeks, a named clinic 4.2 km away, Rs 1,800 first visit, a letter in Urdu and English, and a pharmacist call on day 10.
7. Dark board. "Not accuracy. Referral completion rate." with the note that no Pakistani figure has been published.
8. Dark board. The Nigahban wordmark, the Urdu نگہبان and the word guardian, with the waving mascot and a prompt to save the post.

---

## Sequencing

Post the carousel first — it is the explainer, and saves are what Instagram
reads hardest. Reel 01 two days later, as the emotional proof. Reel 02 on
LinkedIn in the same week as reel 01 on Instagram: it is the one that gets a
reply from somebody who runs a screening programme, and it is the one worth
replying to by hand.

Keep the two keyword asks (`OFFLINE`, `SLIP`) different, and actually send
what you promised within a day. A keyword ask that goes unanswered costs more
than no ask at all.
