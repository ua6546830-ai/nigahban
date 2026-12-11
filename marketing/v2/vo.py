# -*- coding: utf-8 -*-
"""Voiceover with word-level timestamps.

Kokoro-82M, run on CPU. It is the most natural voice reachable from this
container, and — the part that matters here — it returns a start and end time
for every word it says. That is what makes the typography kinetic rather than
decorative: each word on screen lands on the frame its syllable is spoken,
instead of being spread evenly across a guessed duration.

    python3 vo.py reel-a            # renders vo/reel-a/*.wav + reel-a.vo.json

Each script line is rendered on its own so the edit can be cut to the line.
Gaps between lines come from gaps.json, which the film's beat spec owns: a
breath after a hook, a hard stop before a reversal.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
SR = 24000
VOICE = "am_michael"   # American male. af_heart, bm_george and am_fenrir are one edit away.
SPEED = 1.0

# Seconds of silence AFTER each line, by line index. Anything not listed gets
# DEFAULT_GAP. These are the pauses a person actually leaves — a long one after
# the hook, a hard one before a reversal, almost none inside a list.
GAPS = {
    "reel-a": {0: 0.62, 1: 0.40, 2: 0.30, 3: 0.26, 4: 0.58, 5: 0.22,
               6: 0.26, 7: 0.50, 8: 0.34, 9: 0.22, 10: 0.26, 11: 0.46, 12: 0.0},
    "reel-b": {0: 0.52, 1: 0.58, 2: 0.26, 3: 0.30, 4: 0.54, 5: 0.34,
               6: 0.24, 7: 0.46, 8: 0.30, 9: 0.30, 10: 0.52, 11: 0.0},
}
DEFAULT_GAP = 0.30

# Words the G2P has never seen. Without these it returns no phonemes at all and
# the synthesiser throws, so the brand name gets spelled out in IPA once, here.
# The markup goes to the model only — the on-screen word stays as written.
PRON = {
    "Nigahban": "n\u026a\u0261\u0251b\u02c8\u0251n",
}


def phonemize(text):
    for w, ph in PRON.items():
        text = re.sub(rf"\b{w}\b", f"[{w}](/{ph}/)", text)
    return text

# Words that must be heard, so the model is told to lean on them. Kokoro has no
# emphasis markup, so the lever we do have is the cut: these words get a few
# extra frames of air after them in the type layer, not in the audio.
PUNCH = {
    "blind", "painless", "permanent", "never", "once", "earth", "ten",
    "bottleneck", "home", "ends", "number", "accuracy", "2016", "blindness",
}


def trim(w, sr):
    """Kokoro leaves a little dead air; take it off both ends but keep a tail."""
    env = np.abs(w)
    k = max(1, sr // 200)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    on = np.where(env > env.max() * 0.015)[0]
    if not len(on):
        return w, 0.0
    a = max(0, on[0] - sr // 50)
    b = min(len(w), on[-1] + sr // 16)
    return w[a:b], a / sr


def main():
    name = sys.argv[1]
    lines = [l.strip() for l in (HERE / "script" / f"{name}.txt").read_text().splitlines() if l.strip()]
    gaps = GAPS.get(name, {})
    outdir = HERE / "vo" / name
    outdir.mkdir(parents=True, exist_ok=True)

    from kokoro import KPipeline
    pipe = KPipeline(lang_code="a")

    track = []
    meta = []
    t = 0.0
    for i, text in enumerate(lines):
        res = list(pipe(phonemize(text), voice=VOICE, speed=SPEED))
        audio = np.concatenate([np.asarray(r.audio, dtype=np.float32) for r in res])
        toks = [tk for r in res for tk in (r.tokens or [])]

        audio, cut = trim(audio, SR)
        audio = audio / (np.abs(audio).max() + 1e-9) * 0.90
        sf.write(outdir / f"{i:02d}.wav", audio, SR)
        dur = len(audio) / SR

        words = []
        for tk in toks:
            w = (tk.text or "").strip()
            if not w or w in ".,!?;:—-":
                continue
            s, e = tk.start_ts, tk.end_ts
            if s is None or e is None:
                continue
            s, e = max(0.0, s - cut), max(0.0, e - cut)
            if s >= dur:
                continue
            words.append({
                "w": w,
                "t0": round(t + s, 4),
                "t1": round(t + min(e, dur), 4),
                "punch": w.strip(".,").lower() in PUNCH,
            })

        meta.append({
            "i": i, "text": text,
            "t0": round(t, 4), "t1": round(t + dur, 4),
            "words": words,
        })
        track.append(audio)
        gap = gaps.get(i, DEFAULT_GAP)
        if gap > 0:
            track.append(np.zeros(int(gap * SR), dtype=np.float32))
        t += dur + gap
        print(f"  {i:02d}  {dur:5.2f}s  +{gap:4.2f}  {len(words):2d}w  {text[:52]}", flush=True)

    full = np.concatenate(track)
    sf.write(HERE / "vo" / f"{name}.wav", full, SR)
    (HERE / "vo" / f"{name}.vo.json").write_text(json.dumps({
        "voice": VOICE, "sr": SR, "total": round(len(full) / SR, 4), "lines": meta,
    }, indent=1))
    print(f"\n{name}: {len(full)/SR:.2f}s over {len(lines)} lines, voice {VOICE}")


if __name__ == "__main__":
    main()
