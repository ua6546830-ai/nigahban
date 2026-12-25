"""Reads the recalculated workbook and test reports into numbers.json, for deck.js and pitch.py."""
import json, pathlib, openpyxl
H = pathlib.Path(__file__).resolve().parent; REP = H.parent.parent / "reports"
r = json.loads((H / "rows.json").read_text()); ROW, u, m, m2 = r["ROW"], r["u"], r["m"], r["m2"]
wb = openpyxl.load_workbook(H / "nigahban-financial-model.xlsx", data_only=True)
q = lambda s, k: [wb[s].cell(ROW[k], c).value for c in range(3, 15)]
y = lambda s, k: [wb[s].cell(ROW[k], c).value for c in range(15, 18)]
G, Z = wb["Funding"], wb["Summary"]
SC = ["Cautious", "Base", "Strong"]
start = next(r_ for r_ in range(20, 40) if wb["One screen"].cell(r_, 1).value == 200)
out = {
    "cum": {s: q(s, "cum") for s in SC}, "cnt": {s: q(s, "cnt") for s in SC},
    "year": {s: {k: y(s, k) for k in ("rev", "cm", "ovh", "inv", "op", "net", "pat", "cnt")} for s in SC},
    "summary": {Z.cell(i, 1).value: [Z.cell(i, c).value for c in (2, 3, 4)] for i in range(6, 18)},
    "rounds": [[G.cell(i, c).value for c in (2, 3, 4, 5)] for i in range(5, 9)],
    "phase1": [[G.cell(i, 1).value, G.cell(i, 2).value] for i in range(12, 19)],
    "small": [[G.cell(i, 1).value, G.cell(i, 2).value] for i in range(28, 34)],
    "phase3": [[G.cell(i, 1).value, G.cell(i, 2).value] for i in range(36, 39)],
    "screen": {k: [wb["One screen"].cell(v, c).value for c in (2, 3, 4)] for k, v in u.items()},
    "grid": [[wb["One screen"].cell(start + i, c).value for c in range(1, 6)] for i in range(5)],
    "market": {k: wb["Market"].cell(v, 2).value for k, v in m.items()},
    "pilot": {k: wb["Pilot size"].cell(v, 2).value for k, v in m2.items()},
    "patients": json.loads((REP / "patients.json").read_text()),
    "workload": json.loads((REP / "workload.json").read_text()),
    "roc": json.loads((H.parent.parent / "deck" / "roc.json").read_text()),
}
(H / "numbers.json").write_text(json.dumps(out, indent=1))
print(out["pilot"], out["screen"]["be"], out["market"]["rat"])
