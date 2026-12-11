# -*- coding: utf-8 -*-
"""Score and mix.

The music is synthesised rather than licensed: reel 2 in the studio library
still carries a reference track that belongs to its original creator, and the
note in the playbook says to swap it before any commercial use. This one is
original from the first sample, so the film can be posted as it stands.

It is deliberately plain -- a soft pad, a pulse on the beat, a rise into each
step -- because the thing that has to be heard is a health instruction in
Urdu, not the music.
"""
import json
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).parent
SR = 48000
TL = json.loads((HERE / "timeline.json").read_text())
TOTAL = TL["total"]
N = int(TOTAL * SR) + SR // 2
BPM = 84
BEAT = 60.0 / BPM


def env(n, a, d, s=0.0, r=0.0):
    e = np.ones(n)
    ai, di, ri = int(a * SR), int(d * SR), int(r * SR)
    if ai: e[:ai] = np.linspace(0, 1, ai)
    if di: e[ai:ai + di] = np.linspace(1, max(s, .001), min(di, n - ai))
    if di and s: e[ai + di:] = s
    if ri: e[-ri:] *= np.linspace(1, 0, ri)
    return e


def place(buf, sig, t):
    i = int(t * SR)
    j = min(len(buf), i + len(sig))
    if i < len(buf):
        buf[i:j] += sig[:j - i]


def tone(f, dur, kind="sine", a=.01, d=.1, s=.5, r=.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if kind == "sine":
        w = np.sin(2 * np.pi * f * t)
    elif kind == "tri":
        w = 2 * np.abs(2 * ((f * t) % 1) - 1) - 1
    else:
        w = np.sign(np.sin(2 * np.pi * f * t)) * .6
    return w * env(n, a, d, s, r)


def noise(dur, hp=0.0, a=.001, d=.08, r=.02):
    n = int(dur * SR)
    w = np.random.default_rng(5).standard_normal(n)
    if hp:
        k = int(SR / max(hp, 1))
        w = w - np.convolve(w, np.ones(k) / k, mode="same")
    return w * env(n, a, d, 0, r)


def main():
    rng = np.random.default_rng(11)
    bed = np.zeros(N)

    # pad: a slow minor chord that stays out of the way of speech
    for f in (110.0, 164.81, 220.0, 329.63):
        n = N
        t = np.arange(n) / SR
        v = (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.001 * t)) / 1.4
        swell = .5 + .5 * np.sin(2 * np.pi * t / 11.0)
        bed += v * swell * .035

    # pulse on the beat, ducked right down; a soft tick, not a drum kit
    nb = int(TOTAL / BEAT)
    for i in range(nb):
        t = i * BEAT
        bed_sig = tone(58, .18, "sine", .002, .16, 0, .02) * .30
        place(bed, bed_sig, t)
        if i % 2 == 1:
            place(bed, noise(.05, 6000) * .035, t)

    # one rise into each step scene, and a chime when it lands
    for sc in TL["scenes"]:
        if not sc["num"]:
            continue
        t0 = sc["t0"]
        n = int(1.1 * SR)
        t = np.arange(n) / SR
        sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(180, 1500, n)) / SR) * np.linspace(0, .12, n)
        place(bed, sweep, max(0, t0 - 1.1))
        for f, g in ((659.25, .10), (987.77, .07)):
            place(bed, tone(f, 1.5, "sine", .004, 1.4, 0, .1) * g, t0)

    # the shutter on step one, and a confirm tick on step two
    s1 = next(s for s in TL["scenes"] if s["name"] == "step1")
    place(bed, noise(.09, 2500) * .22, s1["t0"] + 2.9)
    s2 = next(s for s in TL["scenes"] if s["name"] == "step2")
    for k, f in enumerate((523.25, 783.99)):
        place(bed, tone(f, .9, "sine", .003, .85, 0, .05) * .10, s2["t0"] + 4.3 + k * .14)

    # voice: each line dropped at its own mark, with the bed ducked under it
    vo = np.zeros(N)
    meta = json.loads((HERE / "vo.json").read_text())
    duck = np.ones(N)
    for sc in TL["scenes"]:
        if not sc["key"]:
            continue
        w, sr = sf.read(HERE / "vo" / f"{sc['key']}.wav")
        if sr != SR:                                   # 16k -> 48k, linear is fine for speech
            x = np.arange(len(w)) / sr
            w = np.interp(np.arange(0, len(w) / sr, 1 / SR), x, w)
        place(vo, w * .95, sc["say0"])
        i0, i1 = int(sc["say0"] * SR), int(min(N, (sc["say1"] + .25) * SR))
        duck[i0:i1] = .34
    # smooth the duck so it does not click
    k = int(.12 * SR)
    duck = np.convolve(duck, np.ones(k) / k, mode="same")

    mix = bed * duck + vo
    mix *= .92 / (np.abs(mix).max() + 1e-9)
    sf.write(HERE / "mix.wav", mix.astype(np.float32), SR)
    print(f"mix.wav  {len(mix)/SR:.2f}s  peak {np.abs(mix).max():.3f}")


if __name__ == "__main__":
    main()
