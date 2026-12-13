# -*- coding: utf-8 -*-
"""The mix.

The rule the brand kit sets is "sound effects on every event". So the mixer
does not take a hand-written cue sheet — it reads the film's own edit
decision list (out/<name>.edl.json, written by the renderer) and derives a
sound from every event in it. A cut cannot exist without a sound on it,
because the cut list is the cue list.

  cut            a swipe, alternating left/right, sized by the vector spent
  polarity flip  a brighter transition plus a short reverse-swell
  counter        a tick run while it climbs, a glass ding when it lands
  dot grid       one tick per dot, then a pluck per filled dot
  card           a pop per row as it arrives
  chips          a pluck per chip
  typing         the keyboard loop under the characters, a click on the click
  phone          the grading blip, a confirmation when REFER lands
  slip           a shutter on the photograph, a low hit on the dead end
  mascot         a soft maximise as he enters
  flash          an impact, scaled by the flash's own amplitude
  end card       an impact and a bloom

Music is synthesised in numpy and locked to the cut grid, ducked under the
voice by its own envelope. The master is finished with ffmpeg's two-pass
loudnorm to I=-14 LUFS, TP=-1, which is the figure in the kit.

    python3 mix.py reel-a
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
SFX = Path("/root/.claude/skills/sound-effects/sfx")
SR = 48000
rng = np.random.default_rng(7)

# ------------------------------------------------------------------ library
_cache = {}


def load(rel, gain=1.0):
    """One SFX file, mono, at 48k, peak-normalised then scaled."""
    if rel not in _cache:
        a, sr = sf.read(str(SFX / rel), dtype="float32", always_2d=True)
        a = a.mean(axis=1)
        if sr != SR:
            n = int(len(a) * SR / sr)
            a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)
        p = np.abs(a).max()
        _cache[rel] = (a / p if p > 1e-6 else a).astype(np.float32)
    return _cache[rel] * gain


def place(bus, buf, t, g=1.0, pan=0.0, pitch=1.0):
    """Add a sound at t seconds. pan -1 left, +1 right."""
    if pitch != 1.0:
        n = int(len(buf) / pitch)
        buf = np.interp(np.linspace(0, len(buf) - 1, n), np.arange(len(buf)), buf).astype(np.float32)
    i = int(t * SR)
    if i < 0:
        buf = buf[-i:]
        i = 0
    j = min(len(bus), i + len(buf))
    if j <= i:
        return
    k = j - i
    bus[i:j, 0] += buf[:k] * g * (1 - max(0.0, pan) * 0.72)
    bus[i:j, 1] += buf[:k] * g * (1 + min(0.0, pan) * 0.72)


# ------------------------------------------------------------------ synth
def env(n, a, d, s=0.0, r=0.0):
    e = np.ones(n, dtype=np.float32)
    ai, di, ri = int(a * SR), int(d * SR), int(r * SR)
    if ai:
        e[:ai] = np.linspace(0, 1, ai)
    if di:
        e[ai:ai + di] = np.linspace(1, s if (s or r) else 0, min(di, n - ai))
    if s or r:
        e[ai + di:] = s
        if ri:
            e[-ri:] *= np.linspace(1, 0, ri)
    return e


def tone(f, dur, kind="saw", a=.004, d=.18, s=0.0, r=0.0, det=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    if kind == "sine":
        w = np.sin(2 * np.pi * f * t)
    elif kind == "tri":
        w = 2 * np.abs(2 * ((f * t) % 1) - 1) - 1
    else:
        w = 2 * ((f * t) % 1) - 1
        if det:
            w = (w + 2 * (((f * (1 + det)) * t) % 1) - 1) * .5
    return (w * env(n, a, d, s, r)).astype(np.float32)


def kick(dur=.34):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 118 * np.exp(-t * 26) + 44
    w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
    cl = (rng.standard_normal(int(.008 * SR)) * np.linspace(1, 0, int(.008 * SR))).astype(np.float32)
    w = w.astype(np.float32)
    w[:len(cl)] += cl * .5
    return w


def hat(dur=.055, bright=1.0):
    n = int(dur * SR)
    w = rng.standard_normal(n).astype(np.float32) * np.exp(-np.arange(n) / SR * (190 / bright))
    return np.diff(w, prepend=0).astype(np.float32)


def sub_drop(dur=1.1, f0=96, f1=34):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * np.exp(np.log(f1 / f0) * (t / dur))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.9)).astype(np.float32)


def noise_swell(dur=.9, up=True):
    n = int(dur * SR)
    w = rng.standard_normal(n).astype(np.float32)
    # one-pole lowpass that opens (or closes) across the swell
    cut = np.linspace(.02, .45, n) if up else np.linspace(.45, .02, n)
    y = np.zeros(n, dtype=np.float32)
    acc = 0.0
    for i in range(0, n, 64):                      # block-wise, close enough
        a = float(cut[i])
        blk = w[i:i + 64]
        for k, v in enumerate(blk):
            acc += a * (v - acc)
            y[i + k] = acc
    e = np.linspace(0, 1, n) ** 2 if up else np.linspace(1, 0, n) ** 2
    return (y * e).astype(np.float32)


def music(total, bpm, sections, root=55.0):
    """A bed that moves when the film moves. sections: [(t, intensity, chord)]."""
    n = int(total * SR)
    out = np.zeros((n, 2), dtype=np.float32)
    beat = 60.0 / bpm
    CH = {"m": [0, 3, 7, 10], "M": [0, 4, 7, 11], "s": [0, 5, 7, 12], "d": [0, 3, 6, 10]}

    def inten(t):
        v, c = sections[0][1], sections[0][2]
        for st, iv, cv in sections:
            if t >= st:
                v, c = iv, cv
        return v, c

    b = 0
    while b * beat < total:
        t = b * beat
        iv, ch = inten(t)
        if iv <= 0:
            b += 1
            continue
        # pad, one chord a bar
        if b % 4 == 0:
            for k, iv2 in enumerate(CH[ch]):
                f = root * 2 ** (iv2 / 12)
                place(out, tone(f, beat * 4.2, "saw", a=.22, d=.1, s=.8, r=1.1, det=.004) * (.052 * iv),
                      t, 1.0, -.35 + .23 * k)
        # pulse
        place(out, kick(), t, .40 * iv)
        if iv > .55:
            place(out, hat(.05, 1.0), t + beat * .5, .13 * iv, .22)
            place(out, hat(.04, 1.4), t + beat * .75, .09 * iv, -.22)
        # arpeggio once the film is building
        if iv > .75:
            ivs = CH[ch]
            f = root * 4 * 2 ** (ivs[b % len(ivs)] / 12)
            place(out, tone(f, beat * .9, "tri", a=.004, d=.34, s=.12, r=.2) * (.14 * iv),
                  t + beat * .5, 1.0, .3 if b % 2 else -.3)
        b += 1
    return out


def duck(bed, voice_env, depth=.62):
    g = 1.0 - depth * voice_env
    return bed * g[:, None]


def vo_env(v, atk=.004, rel=.26):
    """Fast-attack, slow-release follower on the voice: the sidechain key."""
    x = np.abs(v)
    k = int(.012 * SR)
    x = np.convolve(x, np.ones(k) / k, mode="same")
    x = x / (x.max() + 1e-9)
    y = np.zeros_like(x)
    ca, cr = 1 - np.exp(-1 / (atk * SR)), 1 - np.exp(-1 / (rel * SR))
    acc = 0.0
    for i in range(0, len(x), 32):
        tgt = float(x[i:i + 32].max())
        c = ca if tgt > acc else cr
        for k2 in range(min(32, len(x) - i)):
            acc += c * (tgt - acc)
            y[i + k2] = acc
    return np.clip(y * 1.25, 0, 1)


def soft(x, drive=1.0):
    return np.tanh(x * drive) / np.tanh(drive)


# ------------------------------------------------------------------ cue map
SWIPE = ["transition/fs-702773-swipe-wav.ogg", "transition/fs-786514-swoosh-v2.ogg",
         "whoosh/fs-683101-quick-woosh.ogg", "whoosh/fs-264777-swoosh.ogg",
         "transition/fs-683096-woosh.ogg", "whoosh/fs-127197-fast-simple-chop-5-aif.ogg"]
POPS = ["pop/kenney-interface-pluck-001.ogg", "pop/kenney-interface-pluck-002.ogg",
        "pop/fs-824189-pop-in-sfx.ogg", "pop/kenney-interface-drop-002.ogg"]
TICKS = ["tick/fs384187.ogg", "tick/fs528561.ogg", "click/kenney-interface-tick-001.ogg"]
BLIPS = ["ui-blip/kenney-digital-pepsound1.ogg", "ui-blip/kenney-digital-pepsound2.ogg",
         "ui-blip/kenney-ui-rollover2.ogg", "ui-blip/kenney-digital-twotone1.ogg"]


def build_sfx(edl, n):
    bus = np.zeros((n, 2), dtype=np.float32)
    prev_paper = None
    for si, s in enumerate(edl["shots"]):
        t, dur, kind = s["t"], s["t1"] - s["t"], s["kind"]
        pan = -.42 if si % 2 else .42

        # --- the cut itself. Always. Size it by the vector that was spent.
        g = {"x": .34, "up": .44, "z": .5}[s["v"]]
        place(bus, load(SWIPE[si % len(SWIPE)]), t - .055, g, pan, 1.0 + (si % 3) * .07)
        if s["v"] == "z":
            place(bus, sub_drop(.8, 80, 36), t - .02, .26)
        if s["v"] == "up":
            place(bus, noise_swell(.42, True), t - .36, .2, pan)

        # --- a polarity flip is an edit you can hear
        if prev_paper is not None and s["paper"] != prev_paper:
            place(bus, load("transition/fs-856168-cyberpunk-glitch-hologram-tran.ogg"), t - .03, .22, -pan)
            place(bus, load("ding/kenney-interface-glass-001.ogg"), t + .01, .17, pan, 1.3)
        prev_paper = s["paper"]
        if s["blue"]:
            place(bus, load("impact/kenney-sci-lowfrequency-explosion-000.ogg"), t, .3)

        # --- then whatever this shot is doing, beat by beat
        if kind == "count":
            run = s["run"] or .62
            steps = max(5, int(run / .055))
            for i in range(steps):
                place(bus, load(TICKS[i % 3]), t + .05 + i * (run / steps), .085, pan * .5, 1 + i * .02)
            place(bus, load("ding/kenney-interface-confirmation-002.ogg"), t + .05 + run, .34, pan * .4)
        elif kind == "grid":
            for i in range(s["n"]):
                place(bus, load(TICKS[i % 3]), t + i * .022, .07, pan * .4, 1 + i * .03)
            for i in range(s["hit"]):
                place(bus, load(POPS[i % len(POPS)]), t + .3 + i * .05, .2, (i / max(1, s["hit"]) - .5) * .9)
        elif kind == "bars":
            for i in range(2):
                place(bus, load("transition/kenney-interface-scroll-001.ogg"), t + .1 + i * .09, .22, pan)
                place(bus, load(POPS[i]), t + .1 + i * .09, .16, -pan)
        elif kind == "card":
            place(bus, load("pop/kenney-interface-maximize-001.ogg"), t, .22, pan)
            for i in range(s["rows"]):
                place(bus, load(POPS[i % len(POPS)]), t + .16 + i * .11, .19, (i % 2 - .5) * .7, 1 + i * .06)
        elif kind == "chips":
            for i in range(s["items"]):
                place(bus, load(POPS[i % len(POPS)]), t + i * .085, .21, (i / max(1, s["items"]) - .5) * 1.2,
                      1 + i * .07)
        elif kind == "type":
            tend = s["chars"] / s["cps"]
            place(bus, load("typing/fs-447909-keyboard-typing.ogg")[: int(tend * SR)], t + .18, .3, pan * .4)
            place(bus, load("ui-blip/kenney-digital-threetone1.ogg"), t + .22 + tend, .22, -pan)
            if s["click"]:
                place(bus, load("click/kenney-interface-click-001.ogg"), t + s["click"], .42, 0)
                place(bus, load("ding/kenney-interface-confirmation-003.ogg"), t + s["click"] + .02, .3, 0)
        elif kind == "draw":
            if s.get("grade", 9) >= 0 and s.get("grade", 9) < 3:
                place(bus, load("glitch/kenney-sci-computernoise-001.ogg"), t + s["grade"], .2, pan * .5)
                for i in range(6):
                    place(bus, load(BLIPS[i % len(BLIPS)]), t + s["grade"] + .12 + i * .13, .1, pan * .4, 1 + i * .05)
            if 0 <= s.get("result", 9) < 3:
                place(bus, load("ding/kenney-interface-bong-001.ogg"), t + s["result"], .36, 0)
                place(bus, sub_drop(.7, 70, 32), t + s["result"], .22)
            if s["marks"] and s.get("marks_at", -1) and s["marks_at"] > 0:
                for i in range(s["marks"]):
                    place(bus, load(BLIPS[(i + 1) % len(BLIPS)]), t + s["marks_at"] + i * .16, .21,
                          (i - 1) * .4, 1 + i * .09)
            for i in range(s["rows"]):
                place(bus, load(POPS[i % len(POPS)]), t + .08 + i * .28, .19, (i - 1) * .4)
            if "slip" in s["label"].lower() or s["kind"] == "draw" and s.get("marks") == 0 and s["rows"] == 0 \
                    and s.get("grade") is None:
                pass
        elif kind == "mascot":
            place(bus, load("pop/kenney-interface-maximize-002.ogg"), t + .02, .26, pan)
            place(bus, load("ui-blip/kenney-digital-twotone2.ogg"), t + .1, .17, -pan)
        elif kind == "big":
            place(bus, load("impact/kenney-impact-impactsoft-heavy-000.ogg"), t + .02, .22, 0)

        # a breath of air under long shots so nothing sits dry
        if dur > 1.8:
            place(bus, noise_swell(min(dur, 2.4) * .7, False), t + .3, .07, -pan)

    # the camp's shutter and its dead end are specific, not generic
    for s in edl["shots"]:
        if s["kind"] == "draw" and "PAPER TRAIL" in s["label"]:
            place(bus, load("click/kenney-interface-toggle-001.ogg"), s["t"] + .08, .5, 0, .7)
            place(bus, load("impact/fs524817.ogg"), s["t"] + .08, .3, 0)
            place(bus, load("typing/fs-511418-data-reveal-sound.ogg"), s["t"] + .45, .22, .3)
            place(bus, load("impact/kenney-impact-impactpunch-heavy-001.ogg"), s["t"] + .9, .4, 0)

    # flashes
    for ft, amp in edl["flash"]:
        place(bus, load("impact/fs-177242-cinematic-impact.ogg"), ft - .02, .5 * amp, 0)
        place(bus, sub_drop(1.0, 92, 32), ft, .3 * amp)

    # the end card
    e = edl["endAt"]
    place(bus, load("riser/kenney-digital-phaserup2.ogg"), e - .85, .3, 0)
    place(bus, load("impact/fs-222517-dramatic-hit.ogg"), e, .55, 0)
    place(bus, sub_drop(1.6, 110, 30), e, .4)
    place(bus, load("ding/kenney-interface-confirmation-001.ogg"), e + .5, .24, .25)
    place(bus, load("ding/fs-349504-triangle-open-04.ogg"), e + .9, .2, -.25)
    return bus


# ------------------------------------------------------------------ main
BEDS = {
    # (bpm, [(t, intensity, chord)], root)
    # section times follow the voiceover's line starts; both shifted when the
    # hooks were rewritten, so these moved with them
    "reel-a": (84, [(0, .32, "m"), (11.14, .5, "d"), (13.64, .72, "m"),
                    (23.77, .86, "s"), (25.98, 1.0, "M"), (37.27, .74, "M")], 55.0),
    "reel-b": (88, [(0, .5, "M"), (5.83, .34, "m"), (8.16, .68, "M"),
                    (13.72, .5, "m"), (19.56, .7, "d"), (24.58, .4, "d"),
                    (26.23, 1.0, "s"), (31.88, .9, "M"), (34.83, .6, "M")], 58.27),
}


def main():
    name = sys.argv[1]
    edl = json.loads((HERE / "out" / f"{name}.edl.json").read_text())
    total = edl["total"]
    n = int((total + 0.6) * SR)

    v, sr = sf.read(str(HERE / "vo" / f"{name}.wav"), dtype="float32")
    if v.ndim > 1:
        v = v.mean(axis=1)
    if sr != SR:
        v = np.interp(np.linspace(0, len(v) - 1, int(len(v) * SR / sr)), np.arange(len(v)), v).astype(np.float32)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    v = v / (np.abs(v).max() + 1e-9) * 0.86

    bpm, secs, root = BEDS[name]
    bed = music(total + 0.6, bpm, secs, root)[:n]
    fx = build_sfx(edl, n)

    key = vo_env(v)
    mix = duck(bed, key, .66) * 0.92 + duck(fx, key, .34) * 1.0
    mix[:, 0] += v * 1.0
    mix[:, 1] += v * 1.0

    tail = int(.9 * SR)
    mix[-tail:] *= np.linspace(1, 0, tail)[:, None]
    mix = soft(mix * 1.04, 1.35)
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.95

    raw = HERE / "out" / f"{name}.audio.raw.wav"
    out = HERE / "out" / f"{name}.audio.wav"
    sf.write(raw, mix, SR)

    # two-pass loudnorm to the figure the brand kit sets
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(raw),
                         "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(p1.stderr[p1.stderr.rindex("{"):p1.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
          f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}"
          f":offset={j['target_offset']}:linear=true:print_format=summary")
    p2 = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-i", str(raw), "-af", af,
                         "-ar", "48000", "-ac", "2", str(out)], capture_output=True, text=True)
    if p2.returncode:
        raise SystemExit(p2.stderr[-2000:])
    raw.unlink()
    print(f"{name}: in {j['input_i']} LUFS -> target -14, tp {j['input_tp']} -> -1")
    print(p2.stderr.strip().splitlines()[-9:] and "\n".join(p2.stderr.strip().splitlines()[-9:]))
    print(f"  wrote {out}")


if __name__ == "__main__":
    main()
