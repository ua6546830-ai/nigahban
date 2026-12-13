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
| `copy/li-reel-b.txt` | Reel B on LinkedIn | human 79.1 PASS |

Instagram caps hashtags at five a post since 18 December 2025, so five is
the number, and they are topic labels rather than a reach lever. The search
phrases that matter — *diabetic retinopathy screening*, *offline AI*,
*pharmacy* — are written into the body as phrases a person would type.

## The carousel, board by board

| # | Chapter | What it carries |
|---|---|---|
| 01 | The cover | Three stages into blindness. No symptom. · mascot `point-right` |
| 02 | The stake | The symptom card: pain —, blurred vision —, redness —, any warning — |
| 03 | The scale | The ten-dot grid, seven filled · 33 million adults, 7 in 10 unchecked |
| 04 | The supply | 15 specialists per million, one per 66,000 |
| 05 | The turn | So I stopped designing for the clinic · mascot `idea` |
| 06 | The product | The phone, grading offline |
| 07 | The part after | Clinic named, cost quoted, read in Urdu, call on day 10 |
| 08 | Honest about it | 0.911 referable AUC, 0.961 sight-threatening, 56% resolved without a specialist, no clinical validation |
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
| 30.8% adult diabetes prevalence, 33 million adults | IDF Diabetes Atlas, Pakistan |
| 7 in 10 never screened | Pakistani screening-coverage surveys; stated as a ratio, not a point estimate |
| ~15 ophthalmologists per million | Pakistan ophthalmic workforce estimates |
| 1 per 66,000 people | Arithmetic on the line above |
| 90.3% sensitivity, 98.1% specificity, 128,175 images, 54 graders | Gulshan et al., *JAMA* 318(22), December 2016 |
| 0.911 referable AUC, 0.961 sight-threatening AUC, 0.741 QWK, 89.3% conformal coverage, 55.5% resolved without a specialist | This repo, 7,026 held-out EyePACS eyes, `reports/evaluation.json` |
| 0.871 macro AUC across eight ocular findings | This repo, 1,158 held-out ODIR-5K eyes, patient-level split |
| 17 MB, half a second, no internet | The shipped ONNX graph and its browser runtime |
| Rs 0 | What a charitable eye unit (e.g. LRBT) charges |
