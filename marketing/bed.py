# -*- coding: utf-8 -*-
"""A synthesised music bed for the reels.

No sample library is reachable from this container and none is needed: the
bed is four parts, all generated — a sustained pad in a minor ninth, a
filtered pulse on the eighth note, a riser into each scene change, and a
single chime on the verdict and on the end card. It is deliberately quiet
and deliberately boring, because a reel is watched muted most of the time
and the sound's only job is to stop the few who unmute from hearing a void.

    python3 bed.py 22.0 out/reel-01-bed.wav 4.2,9.1,14.6,18.4 11.9,18.8

The third argument is the scene cuts (a riser lands on each) and the fourth
is accent times (a chime).
"""
import sys
import numpy as np
import soundfile as sf

SR = 48000


def adsr(n, a, d, s, r, sus=0.7):
    env = np.ones(n) * sus
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    if a: env[:a] = np.linspace(0, 1, a)
    if d: env[a:a + d] = np.linspace(1, sus, d)
    if r: env[-r:] *= np.linspace(1, 0, r)
    return env


def tone(f, n, kind="sine", detune=0.0):
    t = np.arange(n) / SR
    f = f * (1 + detune)
    if kind == "saw":
        x = 2 * (t * f - np.floor(0.5 + t * f))
    elif kind == "tri":
        x = 2 * np.abs(2 * (t * f - np.floor(0.5 + t * f))) - 1
    else:
        x = np.sin(2 * np.pi * f * t)
    return x.astype(np.float32)


def onepole(x, cutoff):
    """A cheap low-pass; cutoff may be an array, which is the whole point."""
    a = np.exp(-2 * np.pi * np.asarray(cutoff, dtype=np.float64) / SR)
    a = np.broadcast_to(a, x.shape).copy()
    y = np.zeros_like(x, dtype=np.float64)
    prev = 0.0
    for i in range(len(x)):
        prev = (1 - a[i]) * x[i] + a[i] * prev
        y[i] = prev
    return y.astype(np.float32)


def main():
    total = float(sys.argv[1])
    out = sys.argv[2]
    cuts = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
    hits = [float(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 and sys.argv[4] else []
    n = int(total * SR)
    mix = np.zeros(n, dtype=np.float32)

    # ---- pad: D minor add9, three voices, slowly opening filter ----------
    base = 73.42  # D2
    for mult, gain, det in ((1, .50, 0), (1.5, .30, .004), (2.244, .22, -.003), (3.0, .13, .006)):
        v = tone(base * mult, n, "saw", det) + tone(base * mult, n, "tri", -det) * .5
        mix += (v * gain).astype(np.float32)
    cut = 240 + 900 * (np.arange(n) / n) ** 1.4
    mix = onepole(mix, cut) * 0.42

    # ---- pulse: an eighth-note tick at 96 bpm, side-lit, never in front --
    spb = 60.0 / 96
    k = 0
    while k * spb / 2 < total:
        i = int(k * spb / 2 * SR)
        ln = int(0.11 * SR)
        if i + ln < n:
            env = np.exp(-np.linspace(0, 9, ln))
            body = (tone(196.0 if k % 4 else 98.0, ln, "sine") * .5
                    + np.random.default_rng(k).standard_normal(ln).astype(np.float32) * .05)
            mix[i:i + ln] += (body * env * (.16 if k % 2 else .24)).astype(np.float32)
        k += 1

    # ---- risers into each cut -------------------------------------------
    for c in cuts:
        ln = int(0.9 * SR)
        i = max(0, int(c * SR) - ln)
        seg = mix[i:i + ln]
        if len(seg) < ln:
            continue
        t = np.arange(ln) / SR
        sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(220, 1400, ln)) / SR)
        env = (t / t[-1]) ** 2.2 * 0.17
        noise = np.random.default_rng(int(c * 100)).standard_normal(ln).astype(np.float32)
        noise = onepole(noise, np.linspace(400, 7000, ln)) * env * 0.6
        mix[i:i + ln] += (sweep * env + noise).astype(np.float32)

    # ---- chimes ----------------------------------------------------------
    for h in hits:
        ln = int(1.6 * SR)
        i = int(h * SR)
        if i + ln > n:
            ln = n - i
        if ln <= 0:
            continue
        env = np.exp(-np.linspace(0, 7, ln))
        c = (tone(880, ln) * .6 + tone(1320, ln) * .3 + tone(1760, ln) * .16)
        mix[i:i + ln] += (c * env * .20).astype(np.float32)

    # ---- shape: fade in, fade out, soft clip, normalise ------------------
    fi, fo = int(.8 * SR), int(1.3 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = np.tanh(mix * 1.15) * 0.82
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.74
    sf.write(out, mix, SR)
    print(f"{out}  {total:.2f}s  peak {np.abs(mix).max():.3f}")


if __name__ == "__main__":
    main()
