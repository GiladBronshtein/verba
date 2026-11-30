"""Sound for the show, synthesised from nothing. No samples, no libraries, no
licences: every sound is ours. Needs only numpy.

Two layers, both driven by out/timeline.json:
  * cues   - the sounds actions make (a hop always makes the same boing)
  * music  - one continuous bed in C major at 96 bpm; each shot's `mood`
             picks the chords and how busy the pattern is

Piloo's voice is a soft two-reed "toot". The call G4 -> C5 ("pi-loo") is the
channel's audio logo. It must be heard in the title and nowhere be altered.
"""
import json
import math
import wave

import numpy as np

SR = 48000
BPM = 96
BEAT = 60.0 / BPM
BAR = 4 * BEAT


def hz(note):
    """'C4' -> frequency. Sharps as 'F#4'."""
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    n = names[note[0]] + (1 if "#" in note else 0) + 12 * (int(note[-1]) + 1)
    return 440.0 * 2 ** ((n - 69) / 12)


def _t(dur):
    return np.arange(int(SR * dur)) / SR


def _env(n, attack, release):
    e = np.ones(n)
    a, r = min(n, int(SR * attack)), min(n, int(SR * release))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r) ** 1.5
    return e


def _lowpass(x, cutoff):
    """One-pole low-pass; cutoff may be a number or an array."""
    c = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = 1 - np.exp(-2 * math.pi * c / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def _noise(n, seed):
    return np.random.default_rng(seed).uniform(-1, 1, n)


# ------------------------------------------------------------ Piloo's voice

def toot_note(f0, f1, dur, vib=0.0, bright=1.0):
    """One toot gliding from f0 to f1."""
    t = _t(dur)
    n = len(t)
    glide = np.minimum(1.0, t / max(dur * 0.55, 1e-3)) ** 0.8
    f = f0 + (f1 - f0) * glide
    f = f * (1 + vib * 0.012 * np.sin(2 * math.pi * 5.5 * t) * np.minimum(1, t / 0.15))
    ph = 2 * math.pi * np.cumsum(f) / SR
    env = _env(n, 0.03, min(0.12, dur * 0.4))
    x = np.zeros(n)
    for k in range(1, 9):                          # reedy, like a toy trumpet
        amp = (1.0 / k) * (1.0 if k % 2 else 0.55)
        x += amp * np.sin(k * ph) * env ** (1 + 0.25 * (k - 1) / bright)
    x = np.tanh(1.4 * x) * env
    return 0.5 * x


def toot(kind):
    G4, C5 = hz("G4"), hz("C5")
    gap = np.zeros(int(SR * 0.05))
    if kind == "hello":                            # pi-LOO: the audio logo
        return np.concatenate([toot_note(G4, G4, 0.16), gap, toot_note(C5, C5, 0.42, vib=1)])
    if kind == "bye":                              # the logo, falling asleep
        return np.concatenate([toot_note(C5, C5, 0.2), gap, toot_note(G4, G4, 0.55, vib=1)]) * 0.8
    if kind == "yay":
        return np.concatenate([toot_note(C5, C5, 0.11), gap, toot_note(hz("E5"), hz("E5"), 0.11), gap,
                               toot_note(hz("G5"), hz("G5"), 0.5, vib=1.3)])
    if kind == "question":
        return toot_note(hz("E4"), hz("A4"), 0.42)
    if kind == "sad":
        return toot_note(hz("E4"), hz("B3"), 0.7, vib=0.6) * 0.8
    if kind == "effort":
        return toot_note(hz("C4"), hz("D4"), 0.28, bright=0.6)
    if kind == "call":
        return toot_note(C5, C5, 0.8, vib=1.2)
    raise KeyError(f"no toot '{kind}'")


# ------------------------------------------------------------------- effects

def bell(freq, dur=0.6, amp=0.4):
    t = _t(dur)
    x = np.sin(2 * math.pi * freq * t) + 0.35 * np.sin(2 * math.pi * freq * 2.76 * t) * np.exp(-t * 14)
    return amp * x * np.exp(-t * 6.0) * _env(len(t), 0.002, 0.05)


def kalimba(freq, dur=0.7, amp=0.35):
    t = _t(dur)
    x = np.sin(2 * math.pi * freq * t) + 0.25 * np.sin(2 * math.pi * freq * 3.0 * t) * np.exp(-t * 18) \
        + 0.12 * np.sin(2 * math.pi * freq * 5.4 * t) * np.exp(-t * 30)
    return amp * x * np.exp(-t * 4.5) * _env(len(t), 0.003, 0.08)


def thump(freq=85, dur=0.14, amp=0.5, seed=1):
    t = _t(dur)
    x = np.sin(2 * math.pi * (freq * (1 + 0.6 * np.exp(-t * 40))) * t) * np.exp(-t * 26)
    x += 0.25 * _lowpass(_noise(len(t), seed), 500) * np.exp(-t * 60)
    return amp * x


def sfx(sound, p, seed=0):
    if sound.startswith("toot_"):
        return toot(sound[5:])
    if sound == "step":
        return thump(95 + 12 * (seed % 3), 0.1, 0.16, seed)
    if sound in ("land", "plop"):
        return thump(70, 0.2, 0.5 if sound == "land" else 0.4, seed)
    if sound == "boing":
        dur = 0.32
        t = _t(dur)
        f = 220 + 420 * (t / dur) ** 0.7 * (0.7 + float(p.get("height", 0.45)))
        x = np.sin(2 * math.pi * np.cumsum(f) / SR) * (1 + 0.3 * np.sin(2 * math.pi * 28 * t))
        return 0.3 * x * _env(len(t), 0.005, 0.12)
    if sound == "pop":
        t = _t(0.09)
        return 0.4 * np.sin(2 * math.pi * np.cumsum(500 + 900 * t / 0.09) / SR) * _env(len(t), 0.002, 0.05)
    if sound in ("pick", "put"):
        return kalimba(hz("E5") if sound == "pick" else hz("C5"), 0.25, 0.25)
    if sound == "twinkle":
        out = np.zeros(int(SR * 1.0))
        for i, n in enumerate(("E6", "G6", "C7")):
            b = bell(hz(n), 0.6, 0.22)
            s = int(SR * 0.11 * i)
            out[s:s + len(b)] += b
        return out
    if sound == "idea":                             # bright rising arpeggio
        out = np.zeros(int(SR * 1.3))
        for i, n in enumerate(("C6", "E6", "G6", "C7")):
            b = bell(hz(n), 0.8, 0.3)
            s = int(SR * 0.07 * i)
            out[s:s + len(b)] += b
        return out
    if sound == "think":                            # soft tick-tock while Piloo thinks
        dur = float(p.get("dur", 1.6))
        out = np.zeros(int(SR * dur) + SR // 2)
        i, t = 0, 0.0
        while t < dur - 0.2:
            k = kalimba(hz("G4") if i % 2 == 0 else hz("E4"), 0.25, 0.16)
            s = int(SR * t)
            out[s:s + len(k)] += k
            t += BEAT / 2 * 1.5
            i += 1
        return out
    if sound == "grow":
        dur = float(p.get("dur", 1.0))
        t = _t(dur)
        f = 300 + 500 * (t / dur) ** 1.4
        return 0.16 * np.sin(2 * math.pi * np.cumsum(f) / SR) * _env(len(t), 0.05, 0.2) \
            * (1 + 0.25 * np.sin(2 * math.pi * 9 * t))
    if sound == "whoosh":
        dur = float(p.get("dur", 0.5))
        t = _t(dur)
        x = _lowpass(_noise(len(t), seed), 400 + 2600 * np.sin(math.pi * t / dur) ** 2)
        return 0.35 * x * np.sin(math.pi * t / dur) ** 2
    if sound == "splash":
        t = _t(0.45)
        return 0.4 * _lowpass(_noise(len(t), seed), 3500 * np.exp(-t * 6) + 300) * np.exp(-t * 9)
    raise KeyError(f"no sound '{sound}'. Add it in studio/audio.py; do not use audio files.")


# --------------------------------------------------------------------- music

CHORDS = {"C": ("C3", "C4", "E4", "G4"), "F": ("F2", "C4", "F4", "A4"), "G": ("G2", "B3", "D4", "G4"),
          "Am": ("A2", "C4", "E4", "A4"), "Em": ("E2", "B3", "E4", "G4"), "Dm": ("D3", "D4", "F4", "A4")}

# mood -> (chord loop, plucks per bar, pad level, shaker, octave lift)
MOOD = {
    "title":   (("C", "F", "G", "C"), 8, 0.5, True, 12),
    "calm":    (("C", "Am", "F", "G"), 4, 0.6, False, 0),
    "curious": (("C", "F", "C", "G"), 6, 0.4, False, 0),
    "try":     (("C", "G", "Am", "F"), 8, 0.4, True, 0),
    "oops":    (("Am", "Em", "F", "G"), 2, 0.7, False, 0),
    "think":   (("F", "F", "Dm", "G"), 1, 0.8, False, 0),
    "joy":     (("C", "F", "G", "C"), 8, 0.5, True, 12),
    "lullaby": (("C", "F", "C", "G"), 2, 0.9, False, 0),
}


def music(shots, total):
    out = np.zeros(int(SR * (total + 3)))

    def add(x, at, gain=1.0):
        s = int(SR * at)
        e = min(len(out), s + len(x))
        if s < e:
            out[s:e] += gain * x[:e - s]

    def mood_at(t):
        m = shots[0]["mood"]
        for sh in shots:
            if sh["start"] <= t + 1e-6:
                m = sh["mood"]
        return m

    bar, count, prev = 0, 0, None
    while bar * BAR < total:
        t0 = bar * BAR
        mood = mood_at(t0 + BAR * 0.25)
        count = count + 1 if mood == prev else 0
        prev = mood
        loop, plucks, pad, shaker, lift = MOOD[mood]
        chord = CHORDS[loop[count % len(loop)]]
        notes = [hz(n) for n in chord]
        up = 2 ** (lift / 12)
        # bass: one soft note per bar
        tb = _t(BAR * 0.9)
        add(0.22 * np.sin(2 * math.pi * notes[0] * tb) * _env(len(tb), 0.02, 0.5), t0)
        # pad: the chord, slow in and out
        tp = _t(BAR * 1.05)
        padx = sum(np.sin(2 * math.pi * f * (1 + d) * tp) for f in notes[1:] for d in (-0.003, 0.003))
        add(0.03 * pad * padx * _env(len(tp), 0.5, 0.6), t0)
        # kalimba pattern
        order = (1, 2, 3, 2, 1, 3, 2, 3)
        for i in range(plucks):
            f = notes[order[(i + count) % 8]] * up
            add(kalimba(f, 0.7, 0.2), t0 + i * BAR / plucks)
        if shaker:
            for i in range(8):
                tn = _t(0.05)
                tick = _noise(len(tn), 1000 + bar * 8 + i) * np.exp(-tn * 90)
                add(0.035 * (1.0 if i % 2 else 0.5) * tick, t0 + i * BAR / 8)
        # the pi-loo motif answers at the start of every title/joy loop
        if mood in ("title", "joy") and count % 4 == 0:
            add(bell(hz("G5"), 0.4, 0.14), t0)
            add(bell(hz("C6"), 0.8, 0.16), t0 + BEAT / 2)
        bar += 1
    tail = _env(len(out), 0.3, 2.5)
    return out * tail


# ----------------------------------------------------------------------- mix

def render(timeline_path, wav_path):
    with open(timeline_path) as fh:
        tl = json.load(fh)
    total = tl["total"]
    n = int(SR * (total + 3))
    fx = np.zeros(n)
    for i, c in enumerate(tl["cues"]):
        x = sfx(c["sound"], c, seed=i)
        s = int(SR * c["t"])
        e = min(n, s + len(x))
        if 0 <= s < e:
            fx[s:e] += x[:e - s]
    bed = music(tl["shots"], total)[:n]
    # duck the music a little under the effects so the toots stay clear
    hop = SR // 100
    blocks = np.abs(fx[:len(fx) // hop * hop]).reshape(-1, hop).max(axis=1)
    blocks = np.convolve(blocks, np.ones(30) / 30, mode="same")       # 0.3 s smoothing
    level = np.interp(np.arange(n), np.arange(len(blocks)) * hop, blocks)
    duck = 1.0 / (1.0 + 4.0 * level)
    mix = fx + 0.55 * bed * duck
    mix = mix[:int(SR * total)]
    peak = float(np.max(np.abs(mix))) or 1.0
    mix = np.tanh(mix / peak * 1.2) / math.tanh(1.2) * 0.7       # soft limit, peak at -3 dB
    pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
    stereo = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(stereo.tobytes())
    rms = float(np.sqrt(np.mean(mix ** 2)))
    return dict(seconds=round(total, 2), peak_db=round(20 * math.log10(float(np.max(np.abs(mix))) + 1e-9), 1),
                rms_db=round(20 * math.log10(rms + 1e-9), 1), cues=len(tl["cues"]))


def logo_sting(wav_path):
    """The 2.5 second audio logo on its own: pi-loo, with a bell answer."""
    out = np.zeros(int(SR * 2.5))
    x = toot("hello")
    out[int(SR * 0.1):int(SR * 0.1) + len(x)] += x
    for at, n in ((0.85, "E6"), (0.97, "G6"), (1.09, "C7")):
        b = bell(hz(n), 0.9, 0.25)
        s = int(SR * at)
        out[s:s + len(b)] += b[:len(out) - s]
    pcm = (np.clip(out * 0.8, -1, 1) * 32767).astype("<i2")
    with wave.open(wav_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(pcm[:, None], 2, axis=1).tobytes())
