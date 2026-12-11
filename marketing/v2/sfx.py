# -*- coding: utf-8 -*-
"""Sound design and the music bed, synthesised from scratch.

The first version of this film had one whoosh in it. This is the replacement,
and it is built the way a real short is built: a bed, a room, a set of hits
placed on the frames the picture actually cuts on, and a voice that ducks
everything under it.

Layers, quietest to loudest:

    air      filtered noise, one tone per location — a wide open country,
             then the hum of a pharmacy with a fridge in it
    music    sub, pad, pluck arpeggio, kick, offbeat tick. Four sections,
             one per chapter, each on its own chord
    design   impacts on the words the sentence turns on, risers into the
             three hard cuts, a sub drop on the blackout, a two-part
             shutter on the photograph, a resonant sweep for the scan,
             a tick per row the app fills in, a bloom on the end card
    vo       the Kokoro read, which sidechains everything above it

    python3 sfx.py reel-a            -> out/reel-a.audio.wav

Every cue is addressed as (line, word) against the voiceover's own word
timestamps, the same way the picture is, so re-reading the script re-times
the sound with it.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent
SR = 48000
rng = np.random.default_rng(20271231)


# --------------------------------------------------------------------- utils
def n(sec):
    return max(1, int(round(sec * SR)))


def t_axis(sec):
    return np.arange(n(sec)) / SR


def noise(sec, kind="white"):
    x = rng.standard_normal(n(sec)).astype(np.float32)
    if kind == "pink":
        b, a = signal.butter(1, 420 / (SR / 2), "low")
        x = signal.lfilter(b, a, x).astype(np.float32) * 3.2
    return x


def bp(x, f0, q=2.0):
    f0 = np.clip(f0, 20, SR / 2 - 200)
    b, a = signal.iirpeak(f0 / (SR / 2), q)
    return signal.lfilter(b, a, x).astype(np.float32)


def band(x, lo, hi, order=4):
    lo = max(lo, 12) / (SR / 2)
    hi = min(hi, SR / 2 - 300) / (SR / 2)
    b, a = signal.butter(order, [lo, hi], "band")
    return signal.lfilter(b, a, x).astype(np.float32)


def lp(x, f, order=4):
    b, a = signal.butter(order, min(f, SR / 2 - 300) / (SR / 2), "low")
    return signal.lfilter(b, a, x).astype(np.float32)


def hp(x, f, order=3):
    b, a = signal.butter(order, max(f, 12) / (SR / 2), "high")
    return signal.lfilter(b, a, x).astype(np.float32)


def ad(sec, a, d, curve=2.2):
    """attack / decay, in seconds, shaped rather than linear"""
    N = n(sec)
    e = np.zeros(N, dtype=np.float32)
    na = min(n(a), N)
    e[:na] = np.linspace(0, 1, na, dtype=np.float32) ** 0.6
    nd = min(n(d), N - na)
    if nd > 0:
        e[na:na + nd] = (1 - np.linspace(0, 1, nd, dtype=np.float32)) ** curve
    return e


def osc(freq, sec, shape="sine", phase=0.0):
    t = t_axis(sec)
    if np.isscalar(freq):
        ph = 2 * np.pi * freq * t + phase
    else:
        f = np.asarray(freq, dtype=np.float64)[:len(t)]
        ph = 2 * np.pi * np.cumsum(f) / SR + phase
    if shape == "sine":
        return np.sin(ph).astype(np.float32)
    if shape == "tri":
        return (2 / np.pi * np.arcsin(np.sin(ph))).astype(np.float32)
    if shape == "saw":
        return (2 * (ph / (2 * np.pi) % 1.0) - 1).astype(np.float32)
    if shape == "sq":
        return np.sign(np.sin(ph)).astype(np.float32)
    raise ValueError(shape)


def glide(f0, f1, sec, curve=2.0):
    u = np.linspace(0, 1, n(sec)) ** curve
    return f0 + (f1 - f0) * u


# --------------------------------------------------------------------- the bus
class Bus:
    def __init__(self, sec):
        self.N = n(sec)
        self.L = np.zeros(self.N, dtype=np.float32)
        self.R = np.zeros(self.N, dtype=np.float32)

    def add(self, sig, at, gain=1.0, pan=0.0):
        i = int(round(at * SR))
        if i >= self.N:
            return
        s = np.asarray(sig, dtype=np.float32)
        if i < 0:
            s = s[-i:]
            i = 0
        s = s[:self.N - i]
        gl = gain * np.sqrt((1 - pan) / 2 + 0.5 * (1 - abs(pan)) * 0)
        # equal-power pan, kept gentle: a reel is heard on a phone speaker
        th = (pan * 0.5 + 0.5) * np.pi / 2
        self.L[i:i + len(s)] += s * gain * np.cos(th) * 1.414 * 0.707
        self.R[i:i + len(s)] += s * gain * np.sin(th) * 1.414 * 0.707

    def stereo(self):
        return np.stack([self.L, self.R], axis=1)


# --------------------------------------------------------------------- design
def impact(size=1.0, bright=0.6):
    """A hit, in three parts: the transient, the body, the sub."""
    d = 0.46 * size
    click = band(noise(0.035), 1800, 9000) * ad(0.035, 0.0006, 0.032, 3.2) * (0.55 * bright)
    body = (osc(glide(190 * size ** 0.3, 78, d), d, "tri") * ad(d, 0.004, d - 0.004, 2.6) * 0.55)
    sub = (osc(glide(96, 41, d * 1.5), d * 1.5, "sine") * ad(d * 1.5, 0.006, d * 1.5, 1.7) * 0.9 * size)
    out = np.zeros(n(d * 1.5), dtype=np.float32)
    out[:len(click)] += click
    out[:len(body)] += body
    out += sub[:len(out)]
    return lp(out, 11000) * 0.9


def sub_drop(sec=1.5, f0=120, f1=26):
    s = osc(glide(f0, f1, sec, 1.6), sec, "sine") * ad(sec, 0.02, sec - 0.02, 1.25)
    s += osc(glide(f0 * 2, f1 * 2, sec, 1.6), sec, "sine") * ad(sec, 0.02, sec * 0.5, 2.0) * 0.18
    return s.astype(np.float32) * 0.95


def riser(sec=0.95, to=5200):
    """Noise sweeping up through a resonant peak, with a pitched tail."""
    N = n(sec)
    x = noise(sec)
    # a moving bandpass, done in blocks so the sweep is audible and cheap
    out = np.zeros(N, dtype=np.float32)
    blocks = 22
    edges = np.linspace(0, N, blocks + 1).astype(int)
    fs = np.geomspace(220, to, blocks)
    for k in range(blocks):
        a, b = edges[k], edges[k + 1]
        if b <= a:
            continue
        seg = band(x[max(0, a - 400):b], fs[k] * 0.72, fs[k] * 1.45)[-(b - a):]
        out[a:b] = seg
    env = np.linspace(0, 1, N, dtype=np.float32) ** 2.1
    out *= env
    tone = osc(glide(300, 1180, sec, 2.4), sec, "tri") * env * 0.22
    return (out * 0.5 + tone) * 0.9


def rev_swell(sec=1.1, f=2400):
    x = band(noise(sec), 180, f)
    return (x * (np.linspace(0, 1, n(sec), dtype=np.float32) ** 2.6)) * 0.55


def tick(f=2600, size=1.0):
    d = 0.085
    x = bp(noise(d), f, 6) * ad(d, 0.0008, d, 3.4)
    x += osc(f * 1.5, d, "sine") * ad(d, 0.0006, 0.03, 4.0) * 0.3
    return x * 0.5 * size


def shutter():
    """Two mechanical clicks, 42 ms apart, with a little spring in the second."""
    out = np.zeros(n(0.22), dtype=np.float32)
    a = band(noise(0.022), 900, 7000) * ad(0.022, 0.0004, 0.02, 3.6)
    b = band(noise(0.05), 600, 5200) * ad(0.05, 0.0006, 0.046, 2.8)
    out[:len(a)] += a * 0.95
    i = n(0.042)
    out[i:i + len(b)] += b * 0.72
    spring = osc(glide(240, 120, 0.09), 0.09, "tri") * ad(0.09, 0.002, 0.086) * 0.25
    out[:len(spring)] += spring
    return out


def scan_sweep(sec=0.9):
    """Not a whoosh: a resonant peak walking down the band, like a reader."""
    N = n(sec)
    x = noise(sec)
    out = np.zeros(N, dtype=np.float32)
    blocks = 18
    edges = np.linspace(0, N, blocks + 1).astype(int)
    fs = np.geomspace(3400, 460, blocks)
    for k in range(blocks):
        a, b = edges[k], edges[k + 1]
        if b <= a:
            continue
        out[a:b] = bp(x[max(0, a - 300):b], fs[k], 9)[-(b - a):] * 6.0
    env = np.clip(np.sin(np.linspace(0, np.pi, N, dtype=np.float32)), 0, None) ** 0.8
    tone = osc(glide(1500, 420, sec, 1.4), sec, "sine") * env * 0.10
    return (out * env * 0.5 + tone) * 0.8


def ui_confirm():
    d = 0.5
    a = osc(784, d, "tri") * ad(d, 0.003, 0.14, 3.0) * 0.3
    b = np.zeros(n(d), dtype=np.float32)
    s = osc(1175, 0.4, "tri") * ad(0.4, 0.003, 0.34, 3.0) * 0.26
    i = n(0.085)
    b[i:i + len(s)] += s[:len(b) - i]
    return (a + b) * 0.8


def bloom(sec=3.0, root=146.83):
    """The end card: a reversed swell into a stacked fifth, soft and wide."""
    sw = rev_swell(1.2, 5200) * 0.8
    chord = np.zeros(n(sec), dtype=np.float32)
    for mult, g in ((1, .5), (1.5, .3), (2, .28), (3, .14), (4, .10), (6, .05)):
        f = root * mult
        chord += osc(f * (1 + rng.uniform(-.0012, .0012)), sec, "sine") * g
    chord *= ad(sec, 0.05, sec - 0.05, 1.5)
    chord = lp(chord, 6000)
    out = np.zeros(n(sec + 1.2), dtype=np.float32)
    out[:len(sw)] += sw
    i = n(1.0)
    out[i:i + len(chord)] += chord[:len(out) - i] * 0.55
    return out


def air(sec, kind="room"):
    """Room tone. Quiet enough to be felt and not heard."""
    x = noise(sec, "pink")
    if kind == "open":
        x = band(x, 40, 900, 2) * 1.0
    elif kind == "room":
        x = band(x, 60, 2600, 2)
        hum = osc(100, sec, "sine") * 0.18 + osc(150, sec, "sine") * 0.07
        x = x + hum.astype(np.float32) * 0.5
    elif kind == "void":
        x = lp(x, 180, 2) * 1.4
    return x * 0.09


# --------------------------------------------------------------------- music
def section_music(sec, root, intensity, arp=True, kick=True, bpm=76):
    """One chapter of bed: sub, pad, pluck arpeggio, kick, offbeat tick."""
    N = n(sec)
    out = np.zeros(N, dtype=np.float32)
    beat = 60.0 / bpm

    # pad: the chord, detuned, slowly opening
    pad = np.zeros(N, dtype=np.float32)
    for mult, g in ((1, .34), (1.5, .22), (2, .20), (2.5, .10), (3, .12), (4, .07)):
        f = root * mult
        for det in (-1, 1):
            pad += osc(f * (1 + det * 0.0016), sec, "sine") * g * 0.5
    pad = lp(pad, 1100 + 1600 * intensity, 2)
    swell = np.minimum(np.linspace(0, 1, N) * 3.2, 1).astype(np.float32)
    fade = np.minimum(np.linspace(1, 0, N) * 5.0, 1).astype(np.float32)
    out += pad * swell * fade * (0.22 * intensity)

    # sub: the root, pulsed once a beat
    nb = int(sec / beat) + 1
    for k in range(nb):
        at = k * beat
        i = int(at * SR)
        if i >= N:
            break
        d = min(beat * 0.95, sec - at)
        if d <= 0.02:
            break
        s = osc(root / 2, d, "sine") * ad(d, 0.03, d, 1.3)
        out[i:i + len(s)] += s[:N - i] * 0.30 * intensity

    # kick on 1 and 3
    if kick:
        for k in range(nb):
            if k % 2:
                continue
            i = int(k * beat * SR)
            if i >= N:
                break
            d = 0.3
            s = osc(glide(132, 44, d, 1.5), d, "sine") * ad(d, 0.002, d, 1.8)
            cl = band(noise(0.012), 1200, 6000) * ad(0.012, 0.0004, 0.011, 3.0) * 0.22
            s[:len(cl)] += cl
            out[i:i + len(s)] += s[:N - i] * 0.42 * intensity

    # offbeat tick, barely there, to give the bed a pulse you can follow
    for k in range(nb * 2):
        if k % 2 == 0:
            continue
        i = int(k * beat / 2 * SR)
        if i >= N:
            break
        s = tick(5200, 0.5)
        out[i:i + len(s)] += s[:N - i] * 0.16 * intensity

    # pluck arpeggio over the chord, eighth notes, soft triangle
    if arp:
        steps = [1, 1.5, 2, 3, 2, 1.5]
        for k in range(int(sec / (beat / 2)) + 1):
            i = int(k * beat / 2 * SR)
            if i >= N:
                break
            f = root * 2 * steps[k % len(steps)]
            d = 0.42
            s = osc(f, d, "tri") * ad(d, 0.004, d, 2.8)
            s = lp(s, 4200, 2)
            out[i:i + len(s)] += s[:N - i] * 0.085 * intensity

    return out


# --------------------------------------------------------------------- master
def duck(bed, vo_mono, depth=0.62, look=0.05, rel=0.32):
    """Sidechain: the bed steps aside for the voice and comes back slowly."""
    env = np.abs(vo_mono).astype(np.float32)
    k = n(0.02)
    env = np.convolve(env, np.ones(k, dtype=np.float32) / k, mode="same")
    env = env / (env.max() + 1e-9)
    # hold the maximum over a lookahead window, then release
    L = n(look)
    pad = np.concatenate([env[L:], np.zeros(L, dtype=np.float32)])
    env = np.maximum(env, pad)
    a = np.exp(-1.0 / (SR * 0.012))
    r = np.exp(-1.0 / (SR * rel))
    g = np.zeros_like(env)
    prev = 0.0
    for i in range(len(env)):
        x = env[i]
        c = a if x > prev else r
        prev = c * prev + (1 - c) * x
        g[i] = prev
    gain = 1.0 - depth * np.clip(g * 2.6, 0, 1)
    N = len(bed)
    if len(gain) < N:
        gain = np.concatenate([gain, np.ones(N - len(gain), dtype=np.float32)])
    gain = gain[:N]
    return bed * gain[:, None] if bed.ndim == 2 else bed * gain


def limit(x, ceil=0.94, look=0.004):
    L = n(look)
    peak = np.max(np.abs(x), axis=1)
    peak = np.maximum.accumulate(np.concatenate([peak, np.zeros(L, np.float32)])[::-1])[::-1][:len(peak)]
    k = np.ones(L, dtype=np.float32)
    peak = np.convolve(peak, k / L, mode="same")
    need = np.minimum(1.0, ceil / (peak + 1e-9))
    a = np.exp(-1.0 / (SR * 0.0015))
    r = np.exp(-1.0 / (SR * 0.12))
    g = np.ones_like(need)
    prev = 1.0
    for i in range(len(need)):
        v = need[i]
        c = a if v < prev else r
        prev = c * prev + (1 - c) * v
        g[i] = prev
    return x * g[:, None]


def sat(x, drive=1.35):
    return np.tanh(x * drive) / np.tanh(drive)


# --------------------------------------------------------------------- cues
def cues_a(T, TE, TW, total):
    dark, burst, corr, bench = TW(4, 3), T(5), T(7), T(8)
    shot, close = TW(9, 4), T(12)
    end = TE(12) + 0.55
    return dict(
        sections=[
            (0.0,            dark + 1.35, 146.83, 0.50, False, False),   # D  — the silent eye
            (dark + 1.35,    corr + 1.70, 116.54, 0.85, True,  True),    # Bb — the country
            (corr + 1.70,    close - 0.15, 174.61, 0.72, True,  True),   # F  — the build
            (close - 0.15,   total,        146.83, 1.00, True,  True),   # D  — home
        ],
        rooms=[(0.0, burst, "void"), (burst, bench, "open"), (bench, total, "room")],
        events=[
            ("rev",    0.0,            1.0, 0.0),
            ("impact", T(0),           0.9, 0.0),
            ("impact", TW(0, 7),       1.0, 0.0),      # "blind"
            ("riser",  T(1) - 0.85,    0.8, 0.1),
            ("impact", TW(1, 0),       0.8, 0.0),      # "34 million"
            ("impact", TW(2, 2),       0.75, -0.08),   # "painless"
            ("sub",    dark - 0.05,    1.0, 0.0),      # the lights go out
            ("rev",    dark - 0.95,    0.7, 0.0),
            ("riser",  burst - 0.92,   1.0, 0.0),
            ("impact", burst,          1.15, 0.0),     # the eye becomes a country
            ("impact", TW(6, 4),       0.8, 0.12),     # "never"
            ("tick",   TW(6, 0),       0.6, -0.1),
            ("tick",   TW(6, 2),       0.6, 0.1),
            ("riser",  corr - 0.75,    0.75, -0.1),
            ("impact", corr,           0.9, 0.0),      # into the corridor
            ("impact", TW(7, 0),       0.7, 0.1),      # "15"
            ("riser",  bench - 0.70,   0.7, 0.12),
            ("impact", bench,          0.95, 0.0),     # the counter
            ("shutter", shot,          1.0, 0.0),
            ("scan",   shot + 0.06,    0.9, 0.0),
            ("tick",   TW(10, 0),      0.8, -0.14),
            ("tick",   TW(10, 2),      0.8, 0.0),
            ("tick",   TW(10, 4),      0.8, 0.14),
            ("tick",   TW(11, 1),      0.7, -0.12),
            ("tick",   TW(11, 4),      0.7, 0.0),
            ("confirm", TW(11, 7),     0.9, 0.0),
            ("rev",    close - 0.95,   0.9, 0.0),
            ("impact", close,          1.0, 0.0),
            ("impact", TW(12, 7),      1.1, 0.0),      # "This does."
            ("bloom",  end - 0.9,      1.0, 0.0),
        ],
        bloom_root=146.83,
    )


def cues_b(T, TE, TW, total):
    out, neck, camp = T(3), T(4), T(5)
    shot, hole, build, lift = TW(6, 2), TW(8, 4), T(9), T(11)
    end = TE(11) + 0.5
    return dict(
        sections=[
            (0.0,          out - 0.15,  174.61, 0.55, True,  False),   # F  — the 2016 win
            (out - 0.15,   neck + 1.45, 146.83, 0.85, True,  True),    # D  — the decade
            (neck + 1.45,  build - 0.2, 130.81, 0.58, False, True),    # C  — the camp
            (build - 0.2,  total,       155.56, 0.95, True,  True),    # Eb — the build
        ],
        rooms=[(0.0, out, "void"), (out, camp, "open"), (camp, total, "room")],
        events=[
            ("rev",     0.0,           1.0, 0.0),
            ("impact",  T(0),          0.85, 0.0),
            ("impact",  TW(0, 5),      1.0, 0.0),      # "2016"
            ("impact",  TW(1, 5),      0.9, 0.0),      # "blind"
            ("tick",    TW(2, 3),      0.8, -0.14),
            ("tick",    TW(2, 8),      0.8, 0.0),
            ("riser",   out - 0.92,    1.0, 0.0),
            ("impact",  out,           1.15, 0.0),     # out to a dark country
            ("impact",  TW(3, 3),      0.8, 0.1),      # "nobody"
            ("riser",   neck - 0.72,   0.78, -0.1),
            ("impact",  neck,          0.9, 0.0),      # into the bottleneck
            ("impact",  TW(4, 5),      0.95, 0.0),     # "bottleneck"
            ("riser",   camp - 0.70,   0.7, 0.12),
            ("impact",  camp,          0.95, 0.0),     # the camp
            ("shutter", shot,          1.0, 0.0),
            ("scan",    shot + 0.06,   0.85, 0.0),
            ("tick",    TW(6, 5),      0.7, -0.12),
            ("tick",    TW(6, 7),      0.7, 0.1),
            ("impact",  TW(7, 4),      1.0, 0.0),      # "ends"
            ("sub",     hole - 0.05,   0.85, 0.0),     # nothing published
            ("rev",     build - 0.85,  0.8, 0.0),
            ("impact",  build,         0.9, 0.0),
            ("tick",    TW(10, 1),     0.7, -0.12),
            ("tick",    TW(10, 4),     0.7, 0.0),
            ("confirm", TW(10, 7),     0.9, 0.0),
            ("rev",     lift - 0.95,   0.9, 0.0),
            ("impact",  lift,          1.0, 0.0),
            ("impact",  TW(11, 8),     1.05, 0.0),     # "stopped"
            ("bloom",   end - 0.9,     1.0, 0.0),
        ],
        bloom_root=155.56,
    )


CUES = {"reel-a": cues_a, "reel-b": cues_b}

MAKE = {
    "impact":  lambda s: impact(0.6 + 0.6 * s, 0.6),
    "sub":     lambda s: sub_drop(1.7 * s),
    "riser":   lambda s: riser(0.95 * (0.7 + 0.3 * s)),
    "rev":     lambda s: rev_swell(1.05, 4200),
    "tick":    lambda s: tick(2600, s),
    "shutter": lambda s: shutter(),
    "scan":    lambda s: scan_sweep(0.9),
    "confirm": lambda s: ui_confirm(),
}
GAIN = {"impact": 0.70, "sub": 0.78, "riser": 0.30, "rev": 0.26,
        "tick": 0.34, "shutter": 0.55, "scan": 0.30, "confirm": 0.34,
        "bloom": 0.40}


# --------------------------------------------------------------------- main
def main():
    name = sys.argv[1]
    meta = json.loads((HERE / "vo" / f"{name}.vo.json").read_text())
    lines = meta["lines"]

    def T(i):
        w = lines[i]["words"]
        return w[0]["t0"] if w else lines[i]["t0"]

    def TE(i):
        return lines[i]["t1"]

    def TW(i, j):
        w = lines[i]["words"]
        return w[j]["t0"] if j < len(w) else T(i)

    vo_raw, vsr = sf.read(HERE / "vo" / f"{name}.wav", dtype="float32")
    if vo_raw.ndim > 1:
        vo_raw = vo_raw.mean(axis=1)
    vo = signal.resample_poly(vo_raw, SR, vsr).astype(np.float32)

    total = len(vo) / SR + 3.1
    c = CUES[name](T, TE, TW, total)

    bed = Bus(total)
    fx = Bus(total)

    # --- music, section by section, with a short crossfade at each seam
    for (t0, t1, root, inten, arp, kick) in c["sections"]:
        d = max(0.4, t1 - t0 + 0.55)
        bed.add(section_music(d, root, inten, arp, kick), t0, 0.62)

    # --- room tone
    for (t0, t1, kind) in c["rooms"]:
        d = max(0.4, t1 - t0 + 0.6)
        a = air(d, kind)
        xf = n(0.35)
        a[:xf] *= np.linspace(0, 1, xf, dtype=np.float32)
        a[-xf:] *= np.linspace(1, 0, xf, dtype=np.float32)
        bed.add(a, t0, 1.0)

    # --- design
    for ev in c["events"]:
        kind, at, s, pan = ev
        if kind == "bloom":
            fx.add(bloom(3.0, c["bloom_root"]), at, GAIN["bloom"], pan)
        else:
            fx.add(MAKE[kind](s), at, GAIN[kind] * (0.55 + 0.45 * s), pan)

    # --- mix: the bed ducks under the voice, the design layer only a little
    bedS = duck(bed.stereo(), vo, depth=0.60, rel=0.30)
    fxS = duck(fx.stereo(), vo, depth=0.22, rel=0.18)

    voS = np.zeros((bed.N, 2), dtype=np.float32)
    v = vo[:bed.N] * 1.0
    v = hp(v, 95, 2)                      # take the rumble off the read
    v = v - 0.35 * lp(v, 260, 2)          # a little de-mud in the chest band
    v = sat(v * 1.25, 1.1)
    voS[:len(v), 0] = v
    voS[:len(v), 1] = v

    mix = bedS * 0.80 + fxS * 1.0 + voS * 0.92
    mix = sat(mix * 1.05, 1.25)
    mix = limit(mix, 0.94)

    out = HERE / "out" / f"{name}.audio.wav"
    out.parent.mkdir(exist_ok=True)
    sf.write(out, mix, SR)
    peak = float(np.abs(mix).max())
    rms = float(np.sqrt((mix ** 2).mean()))
    print(f"{name}: {len(mix)/SR:.2f}s  peak {20*np.log10(peak+1e-9):.1f} dBFS  "
          f"rms {20*np.log10(rms+1e-9):.1f} dBFS  "
          f"{len(c['events'])} cues, {len(c['sections'])} sections")
    print(f"  -> {out}")


if __name__ == "__main__":
    main()
