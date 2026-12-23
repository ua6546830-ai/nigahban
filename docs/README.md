# docs/ — the briefing, the submission text, the poster

Three deliverables, all built from the same numbers the application reads, in
the same design system as the films and the carousel. Nothing here is typed by
hand that the pipeline already computes.

| File | What it is |
| --- | --- |
| `nigahban-briefing.pdf` | **The briefing document.** 9 pages, A4 portrait. Idea, problem, what it does, what it covers, how it works, validation, safety, trust, limits, regulatory position, 11 numbered references. |
| `brief.html` / `brief.css` | Its source. Edit these, not the PDF. |
| `healthacon-form.md` | **The HealthaCon / PharmEvo submission text.** Every field written to length and ready to paste, plus a bank of spare answers for fields the form may ask that aren't listed. |
| `nigahban-poster-feed-1080x1350.png` | **The Instagram feed poster.** |
| `nigahban-poster-story-1080x1920.png` | **The Instagram story poster.** |
| `poster.html` / `poster.css` | Their source. Both frames come out of one file. |
| `build.js` | Renders `brief.html` to PDF with Chromium, honouring `@page`. |
| `shootposter.js` | Shoots both poster frames at 1:1 — no scaling, Instagram wants the pixels. |
| `fit.js` | Measures every page's content against its box. Run it after any copy edit. |
| `fonts/`, `retina-disc.png`, `wave.webp` | Self-hosted type and brand assets, copied from `marketing/v3`. |

## Rebuilding

```bash
cd docs
node build.js brief        # -> nigahban-briefing.pdf
node shootposter.js        # -> both PNGs
node fit.js brief          # check nothing overflows a page
```

`fit.js` prints the slack in pixels at the bottom of every page. A negative
number means content is running past the margin and the PDF will spill onto an
extra sheet — fix the copy, not the page size.

## Where the numbers come from

Every performance figure in the briefing and on the posters is in
`app/evaluation.json`, `app/model_meta.json` and `app/ocular_meta.json`, all
written by `src/finalize.py` on held-out test data. If the models are retrained,
regenerate those files first and then re-run the two build commands above — the
figures are quoted in prose here, so they do **not** update themselves. The
briefing's §5 table and the poster's stat cards are the two places to check.

## A note on the epidemiology

The Pakistani figures are sourced, dated and caveated in the document itself
rather than in a footnote, because two of them deserve it:

- **31.4% adult prevalence / 34.5 million adults** — IDF Diabetes Atlas, 11th
  edition, 2025. This is the official country table. Secondary reporting quotes
  30.8%; use the Atlas figure.
- **77.2% never screened** — a 25-centre primary-care study with data collected
  in 2009–2010. It is the highest credible number and it is not nationally
  representative. Single-centre studies give 36–57%. The document says all of
  this in the same sentence as the figure, and so should any slide that quotes it.
- **~15 ophthalmologists per million** — 2025 Pakistani press. The ICO workforce
  dataset, last updated 2012, gives ~10. Both are stated.

— Dr Uzair Ahmad, Pharm.D
