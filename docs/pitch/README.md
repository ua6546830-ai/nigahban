# Pitch pack

| File | What it is |
| --- | --- |
| `nigahban-healthacon-2027.pptx` | Conference deck: 16 slides, 4 backup slides, speaker notes, editable charts. About 11 minutes. |
| `nigahban-pitch-document.pdf` | Full pitch document: problem, product, evidence, business, finances, future plan, risks, ask, judge questions. |
| `nigahban-financial-model.xlsx` | Three-year model with three cases. Change the blue cells on Assumptions. |

The deck and the document read their figures from the workbook and `reports/`. To rebuild after changing an assumption in `model.py`:

```bash
python model.py                       # writes the workbook
python <xlsx skill>/scripts/recalc.py nigahban-financial-model.xlsx 90
python pull_numbers.py                # numbers.json
python levers.py <xlsx skill>/scripts/recalc.py    # levers.json
node deck.js <pptx skill>/scripts/apply_theme.js   # needs pptxgenjs
python pitch.py && node pitch_pdf.js  # needs playwright
```

Text that quotes a figure in words, such as speaker notes, is typed by hand. Check it after a rebuild.
