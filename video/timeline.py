# -*- coding: utf-8 -*-
"""Lay the film out around the voiceover, not the other way round.

Every scene boundary is derived from how long the Urdu line actually took to
speak, so the picture can never drift away from the voice.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
vo = json.loads((HERE / "vo.json").read_text())
dur = {l["key"]: l["seconds"] for l in vo["lines"]}
text = {l["key"]: l["text"] for l in vo["lines"]}

OPEN = 1.20          # cold open before the first word
TAIL = 1.60          # breath after the last word
GAP = {"l1": .55, "l2": .55, "l3": .60, "l4": .50, "l5": .50, "l6": .50, "l7": .60}

SCENES = [
    ("open", None, "", ""),
    ("eye",   "l1", "", ""),
    ("silent","l2", "", ""),
    ("shop",  "l3", "", ""),
    ("step1", "l4", "۱", "تصویر"),            # photograph
    ("step2", "l5", "۲", "جانچ"),                  # the scan
    ("step3", "l6", "۳", "منصوبہ"),      # the plan
    ("step4", "l7", "۴", "پیروی"),            # follow-up
    ("close", "l8", "", ""),
]

out, t = [], 0.0
for name, key, num, label in SCENES:
    if key is None:
        out.append({"name": name, "t0": 0.0, "t1": OPEN, "key": None,
                    "say0": None, "say1": None, "text": "", "num": "", "label": ""})
        t = OPEN
        continue
    say0 = t
    say1 = say0 + dur[key]
    t = say1 + GAP.get(key, 0.0)
    out[-1]["t1"] = say0                      # previous scene runs right up to this word
    out.append({"name": name, "t0": say0, "t1": t, "key": key,
                "say0": say0, "say1": say1, "text": text[key],
                "num": num, "label": label})
out[-1]["t1"] = out[-1]["say1"] + TAIL

total = out[-1]["t1"]
tl = {"fps": 30, "w": 1920, "h": 1080, "total": round(total, 3), "scenes": out}
(HERE / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=2))
for s in out:
    print(f"{s['name']:7s} {s['t0']:6.2f} -> {s['t1']:6.2f}")
print(f"\ntotal {total:.2f}s = {round(total*30)} frames at 30fps")
