# Copy, ready to paste

All of it is linted. `caption.py` says READY on all three Instagram
captions; `detect.py` passes both LinkedIn posts. Nothing here gets posted
by anyone but you.

| File | Goes with | Linter |
|---|---|---|
| `copy/ig-reel-a.txt` | Reel A | READY · 1 ask (comment EYES) · 5 tags · human 70.6 |
| `copy/ig-reel-b.txt` | Reel B | READY · 1 ask (save) · 5 tags · human 85.0 |
| `copy/ig-carousel.txt` | The 10 boards | READY · 1 ask (comment NIGAHBAN) · 5 tags · human 82.1 |
| `copy/li-reel-a.txt` | Reel A on LinkedIn | human 75.7 PASS |
| `copy/li-reel-b.txt` | Reel B on LinkedIn | human 85.1 PASS |
| `copy/ig-poster.txt` | The poster, `docs/nigahban-poster-*.png` | READY · 1 ask (comment NIGAHBAN) · 5 tags · human 77.6 |

Instagram caps hashtags at five a post since 18 December 2025, so five is
the number, and they are topic labels rather than a reach lever. The search
phrases that matter — *diabetic retinopathy screening*, *offline AI*,
*pharmacy* — are written into the body as phrases a person would type.

## The carousel, board by board

| # | Chapter | What it carries |
|---|---|---|
| 01 | The cover | Three stages into blindness. No symptom. · mascot `point-right` |
| 02 | The stake | The symptom card: pain —, blurred vision —, redness —, any warning — |
| 03 | The scale | The ten-dot grid, seven filled · 34.5 million adults, 7 in 10 unchecked |
| 04 | The supply | 15 specialists per million, one per 66,000 |
| 05 | The turn | So I stopped designing for the clinic · mascot `idea` |
| 06 | The product | The phone, grading offline |
| 07 | The part after | Clinic named, cost quoted, read in Urdu, call on day 10 |
| 08 | Honest about it | 0.911 referable AUC, 0.961 sight-threatening, 522 of 1,000 eyes sent to a specialist, no clinical validation |
| 09 | The whole thing | The recap, five lines, built to be screenshotted and sent |
| 10 | Nigahban | The one ask: comment NIGAHBAN · mascot `present` |

The shape is the one `/ig-carousel` asks for and the old set did not have: a
cover that survives the grid thumbnail, a stake that stands alone because
Instagram re-serves a carousel from slide two, six slides of one idea each,
a recap people screenshot, and exactly one ask at the end.

Alt text for the set, if you are pasting it in: *Ten dark-blue slides about
offline diabetic-retinopathy screening in Pakistan, with figures on
diabetes prevalence, screening rates and specialist supply, a phone showing
the app, and an illustrated pharmacist character.*

## Where every figure comes from

| Figure | Source |
|---|---|
| 31.4% adult diabetes prevalence, 34.5 million adults | IDF Diabetes Atlas, Pakistan |
| 7 in 10 never screened | Pakistani screening-coverage studies (77.2% in a 25-centre primary-care sample, 2009–2010; 36–57% in single-centre hospital samples). Stated as a ratio, not a point estimate — see `docs/nigahban-briefing.pdf` §2 |
| ~15 ophthalmologists per million | Pakistan ophthalmic workforce estimates |
| 1 per 66,000 people | Arithmetic on the line above |
| 90.3% sensitivity, 98.1% specificity, 128,175 images, 54 graders | Gulshan et al., *JAMA* 2016;316(22):2402–2410 |
| 0.911 referable AUC, 0.961 sight-threatening AUC, 0.741 QWK, 89.3% conformal coverage, 478 of 1,000 eyes go home (23 with missed referable disease), 522 go to a specialist | This repo, 7,026 held-out EyePACS eyes, `reports/evaluation.json` and `reports/workload.json` |
| 0.878 macro AUC across eight ocular findings | This repo, 1,158 held-out ODIR-5K eyes, patient-level split |
| 17 MB, half a second, no internet | The shipped ONNX graph and its browser runtime |
| Rs 0 | What a charitable eye unit (e.g. LRBT) charges |
