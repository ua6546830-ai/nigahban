# Instagram caption — Nigahban carousel (8 slides)

```
34.5 million Pakistanis have diabetes. Almost none get their retinas checked. So I built the screen, and the part after it.

That is 31.4% of adults, the highest rate on earth. Diabetic retinopathy is one of the largest causes of preventable blindness and it is painless right up until the damage cannot be undone. In clinic studies here, over 70% of people with diabetes had never had retinal screening.

The accuracy was solved in 2016, when Google published a retinal model in JAMA at 90.3% sensitivity. A decade later the patient in Karachi still is not screened. Not because the maths is hard, but because nobody owns the step, the camera lives in a tertiary hospital, and cloud AI needs a signal and a budget.

So Nigahban is three layers and only the first is a model.

The sensor: a grader trained on 25,290 real retina photographs, small enough to run offline inside a phone browser in under a second. No upload, no server, the photo never leaves the device.

The rails: it is allowed to say it does not know. Instead of one grade and a confidence score nobody can check, it returns the set of grades it cannot rule out, with a coverage guarantee that holds on data it has never seen. One grade, screened at the counter. Three grades, a human reads it.

The agent: a referral slip is not a plan. An agent reads that set, finds a real eye hospital, and writes the plan around whatever the patient says will actually stop them going, with a script in Urdu, Sindhi, Punjabi or Pashto. If they do not attend, it is told the plan failed and may not repeat it.

What it cannot do yet: trained on American and Chinese eyes, so it must be revalidated on Pakistani retinas before anyone claims anything. It triages, it does not diagnose. It is not a registered device. It refuses blurred photographs instead of guessing.

Built for HealthaCon 2027, which asks what AI in healthcare should actually do here. I think the answer is the boring part nobody owns: making sure the patient was treated.

Comment RETINA and I will send you the full write-up.

#DiabeticRetinopathy #HealthaCon #DigitalHealthPakistan #MedicalAI #PharmacyPakistan
```

## Alt text (paste per slide in Advanced settings → Write alt text)

1. Off-white cover reading “I trained an AI to catch diabetic blindness”, with the 3D mascot in a white lab coat standing at the right.
2. Off-white slide headed “Pakistan is first in the world for diabetes”, listing 34.5 million adults with diabetes, a 31.4% rate, and over 70% never given a retinal exam.
3. Dark navy slide reading “The algorithm was solved in 2016. The delivery never was.”, citing the 2016 JAMA paper below.
4. Off-white slide headed “A grader small enough to live in a browser tab”, listing 25,290 training photographs, MobileNetV3 at 4.2 million parameters, and a second model for the rest of the eye.
5. Off-white slide headed “It is allowed to say I don’t know”, showing two panels: a single grade in a set, screened at the counter, and a set of three grades sent to a human.
6. Dark slide reading “A referral slip is not a plan”, listing a named clinic with its real cost, a script in the patient’s language, and a re-plan when they do not attend.
7. Off-white slide headed “What it cannot do — yet”, listing training on non-Pakistani eyes, triage rather than diagnosis, and refusal of unreadable photographs.
8. Dark closing slide reading “We do not count scans. We count the patients who were seen.”, with the Urdu word نگہبان meaning guardian, and the waving mascot at the right.

## Posting notes

- No link in the caption — captions are not clickable. Keep uzair-portfolio-murex.vercel.app in the bio.
- First comment, post it yourself right after publishing: “Full write-up, the deck and the live demo: uzair-portfolio-murex.vercel.app”
- Slides are in your brand system: #3F6DFF, Poppins over Inter, Playfair italic for the one emphasised word, the cross chip and series name top left, the mascot on slides 1 and 8.
- Export the slides from the canvas at 1080 × 1350.
