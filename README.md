# Nigahban — نگہبان

**A retinal screen at the pharmacy counter — and an agent that makes sure the patient is actually treated.**

Built for **HealthaCon 2027** (PharmEvo × Technology Park & Incubation Center, ICCBS, University of Karachi)
by **Dr Uzair Ahmad, Pharm.D** — independent builder.
[uzair-portfolio-murex.vercel.app](https://uzair-portfolio-murex.vercel.app/)

Source: [github.com/ua6546830-ai/nigahban](https://github.com/ua6546830-ai/nigahban) ·
Deploying it: [DEPLOY.md](DEPLOY.md) ·
The films and the feed copy: [marketing/v3](marketing/v3/README.md)

> **Not a medical device.** A research prototype trained on United States (EyePACS) and
> Chinese (ODIR-5K) screening populations. It has not been validated on Pakistani eyes
> and is not registered with DRAP. It triages toward a human ophthalmologist; it does
> not diagnose.

---

## Why

Pakistan has the highest age-standardised diabetes prevalence in the world — about
**34.5 million** adults, **31.4%** of the adult population, projected to reach 70.2
million by 2050 (IDF Diabetes Atlas, 11th ed.). Diabetic retinopathy is painless until
it is permanent, and in Pakistani clinic-based studies **over 70%** of people with
diabetes had never had a retinal examination. There are roughly **15 ophthalmologists
per million people**, and no national DR screening guideline from the Pakistan Diabetic
Association or the Ophthalmological Society of Pakistan.

The algorithm has not been the bottleneck since Gulshan et al. (*JAMA* 2016;316(22):2402–2410)
reported 90.3% sensitivity and 98.1% specificity for referable retinopathy. **Delivery is
the bottleneck**: no one owns the screening step, fundus cameras sit in tertiary
hospitals, cloud inference needs connectivity and money, and a referral slip is not a
plan.

Nigahban attaches screening to a visit that already happens — the monthly medicine
refill — runs the models **on the device**, and then owns the part everyone else drops.

## Three layers, and only the first is a model

**1 · The sensor.** Two MobileNetV3 graders exported to ONNX and run in the browser
through ONNX Runtime WebAssembly. Diabetic retinopathy 0–4 from EyePACS; eight-class
ocular disease (normal, diabetes, glaucoma, cataract, AMD, hypertension, myopia, other)
from ODIR-5K. 17 MB, offline, under a second on a mid-range CPU, with a class-activation
map so you can see where it looked.

**2 · The rails.** Split conformal prediction (`src/conformal.py`) turns the softmax into
a **set** of grades with a distribution-free coverage guarantee at α = 0.10. A singleton
set is screened at the counter; a wide set is a patient the model has formally declined
to grade. That makes deferral a *provable policy* rather than a threshold somebody
picked, and it translates directly into specialists consumed per 1,000 screens.

**3 · The agent.** An LLM agent with three tools — `get_screening_result`,
`search_clinics`, `save_care_plan` — reads the **conformal set rather than the point
grade** and plans for the worst grade still in it. It may not name a clinic it has not
searched for. It designs around the barrier the patient actually stated, writes a spoken
script in Urdu, Sindhi, Punjabi, Pashto or English, and a referral letter. When a patient
is logged as *did not attend*, the agent is told the previous plan failed and may not
repeat it.

**The endpoint.** The registry reports **referral completion rate** — the share of
referred patients who were actually seen. Not scans performed, not sensitivity.

## What is here

```
src/preprocess.py       EyePACS parquet -> retina-cropped 256 px uint8 memmap cache
src/preprocess_odir.py  ODIR-5K, split by PATIENT so no eye pair straddles a split
src/data.py             dataset + augmentation (incl. 180° rotation: fundus has no up)
src/metrics.py          quadratic weighted kappa, ordinal decoding, screening metrics
src/train.py            MobileNetV3-Large, 5-class, ordinal-smoothed CE, EMA weights
src/train_odir.py       the 8-class ocular model, image-only on purpose (see below)
src/conformal.py        split conformal calibration, prediction sets, workload model
src/export_onnx.py      single-file ONNX export with a class-activation-map output
src/export_odir.py      the same for the ocular model
src/finalize.py         calibrates on val, evaluates on test, writes evaluation.json
src/pipeline.sh         the whole run, end to end

app/                    the product: Screen / Plan the referral / Follow it up
manual/                 the counter manual a pharmacist actually reads
deck/                   the pitch deck
carousel/               the Instagram carousel + linted caption
poster/                 the roll-up banner (850 × 2000 mm), with a QR to the demo
marketing/v3/           the two films, the ten-board carousel and the linted copy
docs/                   the briefing PDF, the HealthaCon submission text, the IG posters
reports/                training history and evaluation.json
```

## Models

| | Diabetic retinopathy | Ocular disease |
|---|---|---|
| Backbone | `mobilenetv3_large_100`, 4.2 M params | the same |
| Input | 224 × 224, retina-cropped, square-padded | the same |
| Data | EyePACS — 25,290 / 2,810 / 7,026, grades 0–4 | ODIR-5K — 4,466 / 768 / 1,158, 8 classes |
| Split | provided | **by patient**, seed 13 |
| Loss | ordinal-smoothed CE (neighbours penalised less) | class-weighted CE, label smoothing 0.05 |
| Sampling | rebalanced at 1/√frequency (raw set is 73% grade 0) | class weights at `(N/8c)^0.5` |
| Decoding | `E[grade] = Σ i·pᵢ`, cut points fitted on val for QWK | argmax, macro AUC / macro F1 |
| Reading | four views averaged — as photographed, hflip, vflip, both | the same |
| Export | single-file ONNX, ~17 MB, 7×7 CAM second output | the same |

Headline metrics are written to `reports/evaluation.json` by `src/finalize.py`, on the
held-out test splits, which are never seen in training, threshold fitting or conformal
calibration.

**The EyePACS split is by eye, not by patient.** For 5,038 of the 7,026 test eyes the
same patient's other eye is in the training set. `src/patients.py` repeats the scores on
the 1,988 eyes whose patient is not: referable AUC is unchanged at 0.911, sight-threatening
AUC falls from 0.961 to 0.942, and the counter rule sends 94.4% of sight-threatening eyes
(85 of 90) to a doctor. Counted by patient, with both eyes checked (719 patients), 327 of
1,000 go home, 312 need only their photographs read by a doctor and 362 are referred in
person; 11 of 1,000 go home with missed referable disease.

## Design decisions worth defending

- **Screening metrics, not accuracy.** Accuracy is meaningless at 73% grade-0
  prevalence. We report quadratic weighted kappa, referable-disease (grade ≥ 2) AUC and
  sensitivity at fixed specificity.
- **The conformal set is the clinical output.** The point grade is shorthand. Every
  downstream decision — the urgency, the agent's plan, the deferral — reads the set.
- **Sensitivity over specificity.** A false alarm costs one clinic visit; a miss costs
  an eye.
- **Ungradable images are refused.** Confidently grading an unreadable photo is the main
  real-world failure of deployed retinal AI. The browser scores brightness, Laplacian
  focus and retinal coverage before it will grade anything.
- **Four views of every eye.** A fundus photograph has no canonical orientation, so
  the same graph is run over the image and its three flips and the probabilities are
  averaged. `src/tta.py` is the experiment that justified the cost: it is the only
  honest accuracy lever left on four CPU cores — both backbones had converged by epoch
  7 — and it moves the share of eyes left with a single possible grade by six points at
  the same accuracy on those eyes. By the counter rule, 478 of 1,000 eyes go home
  (23 of them with missed referable disease) and an ophthalmologist reads 522
  (`src/workload.py`). The browser does the same four passes, because a
  conformal threshold calibrated on an average of four views is only valid for a system
  that reads four.
- **Identical preprocessing in Python and JavaScript.** `app/app.js` reimplements
  `src/preprocess.py` step for step, so the browser sees exactly what training saw.
- **A small model on purpose.** MobileNetV3 is not the most accurate backbone available;
  benchmarked here at 38.1 img/s against EfficientNet-B0's 18.9, it is the one that runs
  offline on a mid-range Android phone. That constraint is the product.
- **The ocular model is image-only.** ODIR ships age and sex, and adding them lifts the
  metric — because cataract and AMD correlate so strongly with age that the network can
  shortcut past the retina. A model that is right for the wrong reason fails the moment
  the population shifts, so the context inputs are deliberately excluded.
- **No invented clinic contact details.** The directory lists eleven real Pakistani
  institutions with honest cost labels. Phone numbers were left out rather than guessed.

## Running it

```bash
pip install torch torchvision timm pyarrow scikit-learn onnx onnxruntime onnxscript
export HF_HUB_DISABLE_XET=1        # the Xet backend is blocked on many networks
python src/preprocess.py           # builds the EyePACS cache
python src/preprocess_odir.py      # builds the ODIR cache, split by patient
bash  src/pipeline.sh              # train -> export -> train -> export -> finalize
cd app && python -m http.server 8077     # then open http://localhost:8077
```

Training is ~2.5 h for the DR model and ~40 min for the ocular model on 4 CPU cores,
with no GPU.

## Known limitations

1. **Domain shift.** EyePACS is a US screening population and ODIR a Chinese one.
   Re-validation on Pakistani fundus images is Phase 1, not a footnote.
2. **No capture hardware yet.** The pipeline assumes a smartphone with a +20 D
   condensing lens or an existing handheld fundus camera; neither is tested here.
3. **No Pakistani referral-adherence baseline exists.** A web search found none
   published, so there is nothing to compare the completion rate against. Establishing
   that baseline is a deliverable, and publishable in its own right.
4. **CAM is an approximation.** The head's non-linearity sits after global pooling, so
   the spatial map indicates attention, not lesion segmentation.
5. **No macular oedema grading.** DMO is a separate, clinically important axis this
   model does not address.
6. **Conformal coverage is marginal, not conditional.** The 90% guarantee holds across
   the population, not within every subgroup. Subgroup-conditional coverage needs the
   local validation set.

## Data

- EyePACS / Kaggle Diabetic Retinopathy Detection, via the Hugging Face mirror
  `youssefedweqd/Diabetic_Retinopathy_Detection`.
- ODIR-5K, via the Hugging Face mirror `bumbledeep/odir`.
- The five sample images shipped with the app are from the held-out EyePACS test split.

## Credits

Conceived, trained, built and written by **Dr Uzair Ahmad, Pharm.D**
Built solo; looking for an ophthalmologist to own clinical governance and an engineer to
own the capture rig.

[uzair-portfolio-murex.vercel.app](https://uzair-portfolio-murex.vercel.app/)
