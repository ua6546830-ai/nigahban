"""Re-runs the real workbook with one or two inputs changed (Base case). Writes levers.json.

    python levers.py /path/to/recalc.py
"""
import json, pathlib, subprocess, sys, tempfile
import openpyxl
H = pathlib.Path(__file__).resolve().parent
r = json.loads((H / "rows.json").read_text()); R = r["R"]
CASES = [("Base case", {}),
         ("A sponsor buys the lens kits", {"kitpay": 1}),
         ("Price PKR 400, not 250", {"p_sp": 400, "p_pt": 400}),
         ("Price PKR 400, and a sponsor buys the kits", {"p_sp": 400, "p_pt": 400, "kitpay": 1}),
         ("Three patients a day, not 1.5", {"ppd": 3}),
         ("Price PKR 200, not 250", {"p_sp": 200, "p_pt": 200}),
         ("One patient a day, not 1.5", {"ppd": 1}),
         ("Registration two quarters later", {"reg_q": 10})]
out = []
with tempfile.TemporaryDirectory() as t:
    for name, ch in CASES:
        wb = openpyxl.load_workbook(H / "nigahban-financial-model.xlsx")
        for k, v in ch.items(): wb["Assumptions"].cell(R[k], 4).value = v
        f = pathlib.Path(t) / "m.xlsx"; wb.save(f)
        res = json.loads(subprocess.run([sys.executable, sys.argv[1], str(f), "90"], capture_output=True, text=True).stdout)
        assert res["status"] == "success" and res["total_errors"] == 0, res
        z = openpyxl.load_workbook(f, data_only=True)["Summary"]
        s = {z.cell(i, 1).value: z.cell(i, 3).value for i in range(6, 18)}
        out.append([name, s["Funding needed over three years"], s["Operating result in the last quarter"],
                    s["First quarter the operation covers its team"], s["Counters needed to cover the team"], s["Left for Nigahban from each screen"]])
        print(out[-1])
(H / "levers.json").write_text(json.dumps(out, indent=1))
