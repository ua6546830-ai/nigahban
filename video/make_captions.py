# -*- coding: utf-8 -*-
"""Write WebVTT, SRT and a bilingual transcript from timeline.json.

The video is the one asset in this project that a reader cannot grep. These
three files make its words searchable: the VTT rides along with the player,
the SRT goes to anything that will not read VTT, and the markdown is what a
person or a model reads when there is no player at all.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
TL = json.loads((HERE / "timeline.json").read_text())

EN = {
    "l1": "Diabetes takes your sight away in silence.",
    "l2": "There is no pain, so it is found only once it is already late.",
    "l3": "Nigahban runs this check at the medical store in your own neighbourhood.",
    "l4": "Step one. The pharmacist photographs your eye with a small clip-on lens.",
    "l5": "Step two. The photograph is graded inside that same phone — in one second, with no internet.",
    "l6": "Step three. If there is risk, you get the hospital's name, what it will cost, and a letter addressed to the doctor.",
    "l7": "Step four. The pharmacist telephones to ask whether you went.",
    "l8": "Nigahban. Protecting sight, in your own neighbourhood.",
}


def clock(t, comma=False):
    h = int(t // 3600)
    m = int(t % 3600 // 60)
    s = t % 60
    sep = "," if comma else "."
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", sep)


def main():
    cues = [s for s in TL["scenes"] if s["key"]]

    vtt = ["WEBVTT", "", "NOTE", "Nigahban — patient explainer (Urdu).", ""]
    srt = []
    rows = []
    for i, s in enumerate(cues, 1):
        a, b = s["say0"], s["say1"]
        ur, en = s["text"], EN[s["key"]]
        vtt += [f"{i}", f"{clock(a)} --> {clock(b)}",
                f"<v Narrator>{ur}", f"<lang en>{en}</lang>", ""]
        srt += [f"{i}", f"{clock(a, True)} --> {clock(b, True)}", ur, en, ""]
        rows.append((a, b, s["name"], ur, en))

    (HERE / "nigahban-urdu-explainer.ur.vtt").write_text("\n".join(vtt), encoding="utf-8")
    (HERE / "nigahban-urdu-explainer.srt").write_text("\n".join(srt), encoding="utf-8")

    md = [
        "# Nigahban — patient explainer: transcript",
        "",
        "Runtime 49.2 s · 1920×1080 · 30 fps · spoken Urdu, synthesised with",
        "Meta MMS-TTS (`facebook/mms-tts-urd-script_arabic`), burnt-in Urdu captions.",
        "English below each line is a translation, not a dub.",
        "",
        "File: `video/nigahban-urdu-explainer.mp4`  ",
        "Captions: `video/nigahban-urdu-explainer.ur.vtt`, `video/nigahban-urdu-explainer.srt`",
        "",
        "| # | In | Out | Scene | Urdu | English |",
        "|---|----|-----|-------|------|---------|",
    ]
    for i, (a, b, name, ur, en) in enumerate(rows, 1):
        md.append(f"| {i} | {a:.2f} | {b:.2f} | {name} | {ur} | {en} |")
    md += [
        "",
        "## What is on screen",
        "",
        "| Scene | Seconds | Picture |",
        "|-------|---------|---------|",
        "| open | 0.0–1.2 | Mark draws itself on deep ink; the wordmark نگہبان fades up. |",
        "| eye | 1.2–5.4 | A single eye, iris lit, retinal vessels tracing in. |",
        "| silent | 5.4–11.2 | The same eye dimming to black — sight lost without pain. |",
        "| shop | 11.2–16.9 | A neighbourhood medical store; the pharmacist mascot presents the counter. |",
        "| step1 | 16.9–22.8 | Phone with a clip-on lens framing an eye; capture reticle locks. |",
        "| step2 | 22.8–30.5 | Retina photograph under a scan line beside a neural network; 0.47 s, OFFLINE badge. |",
        "| step3 | 30.5–37.8 | Referral card: grade, hospital name, cost in rupees, letter to the doctor. |",
        "| step4 | 37.8–43.8 | Call-back screen, completion counter rising. |",
        "| close | 43.8–49.2 | Mascot waving beside the wordmark and the credit line. |",
        "",
        "Built by Dr Uzair Ahmad, Pharm.D — https://uzair-portfolio-murex.vercel.app/",
        "",
    ]
    (HERE / "TRANSCRIPT.md").write_text("\n".join(md), encoding="utf-8")
    print("wrote vtt, srt, TRANSCRIPT.md —", len(rows), "cues")


if __name__ == "__main__":
    main()
