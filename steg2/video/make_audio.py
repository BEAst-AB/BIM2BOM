"""Syntetiserar musik och ljudeffekter till videon i public/audio/.

Allt ljud räknas fram här (numpy, fast slumpfrö), så det finns inga
licensfrågor och ingen nedladdning. Körs automatiskt före studio och render.
"""

import argparse
import wave
from pathlib import Path

import numpy as np

SR = 44100
OUT = Path(__file__).parent / "public" / "audio"
rng = np.random.default_rng(7)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def t_axis(sec):
    return np.arange(int(sec * SR)) / SR


def lowpass(x, width):
    """Glidande medelvärde; width i sampel, skalär eller per sampel."""
    cs = np.concatenate([[0.0], np.cumsum(x)])
    n = np.arange(len(x))
    w = np.maximum(1, np.broadcast_to(np.asarray(width, dtype=int), n.shape))
    lo = np.maximum(0, n + 1 - w)
    return (cs[n + 1] - cs[lo]) / (n + 1 - lo)


def write(name, left, right=None):
    right = left if right is None else right
    st = np.stack([left, right], axis=1)
    st = st / max(1e-9, np.abs(st).max()) * 0.89
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / name), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((st * 32767).astype("<i2").tobytes())


# ---------------------------------------------------------------- musik

BPM = 96
BEAT = 60 / BPM
BAR = 4 * BEAT
# lugn dur-progression, två takter per ackord: Cmaj7 Am7 Fmaj7 G6 Em7 Am7 Dm7 G
CHORDS = [
    [48, 55, 59, 64, 67],
    [45, 52, 55, 60, 64],
    [41, 48, 52, 57, 64],
    [43, 50, 55, 59, 64],
    [40, 47, 55, 59, 62],
    [45, 52, 55, 60, 64],
    [38, 50, 53, 57, 60],
    [43, 50, 53, 59, 62],
]
LOOP = len(CHORDS) * 2 * BAR  # 40 s


def pad(freqs, sec, detune):
    t = t_axis(sec)
    y = np.zeros_like(t)
    for f in freqs:
        for k, a in ((1, 1.0), (2, 0.35), (3, 0.12)):
            y += a * np.sin(2 * np.pi * f * k * (1 + detune) * t + rng.uniform(0, 6.28))
    att = np.minimum(1, t / 1.2)
    rel = np.minimum(1, (sec - t) / 1.5)
    return y * att * np.clip(rel, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.2 * t))


def pluck(f, sec=0.9):
    t = t_axis(sec)
    y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
    return y * np.exp(-t * 5.5) * np.minimum(1, t / 0.004)


def place(buf, clip, at):
    i = int(at * SR) % len(buf)
    n = min(len(clip), len(buf) - i)
    buf[i : i + n] += clip[:n]
    if n < len(clip):  # runt slingans slut, så att den loopar sömlöst
        buf[: len(clip) - n] += clip[n:]


def music_loop(cycle):
    n = int(LOOP * SR)
    L, R, bass, arp, hat = (np.zeros(n) for _ in range(5))
    for c, notes in enumerate(CHORDS):
        t0 = c * 2 * BAR
        freqs = [hz(m + 12) for m in notes[1:]]
        place(L, pad(freqs, 2 * BAR + 1.5, -0.0025), t0)
        place(R, pad(freqs, 2 * BAR + 1.5, +0.0025), t0)
        bt = t_axis(2 * BAR)
        b = np.sin(2 * np.pi * hz(notes[0]) * bt) * np.minimum(1, bt / 0.05) * np.exp(-bt * 0.6)
        place(bass, b, t0)
        # åttondelsarpeggio; varannan slinga lite tätare
        order = [1, 2, 3, 4, 3, 2, 4, 3] if cycle % 2 == 0 else [1, 3, 2, 4, 1, 4, 3, 2]
        for s in range(16):
            if cycle == 0 and c < 2 and s % 2:  # gles start
                continue
            place(arp, pluck(hz(notes[order[s % 8]] + 24)) * (1.0 if s % 4 == 0 else 0.7), t0 + s * BEAT / 2)
        for s in range(16):
            if s % 2 == 1:
                nz = rng.standard_normal(int(0.06 * SR))
                nz = (nz - lowpass(nz, 6)) * np.exp(-np.arange(len(nz)) / SR * 70)
                place(hat, nz, t0 + s * BEAT / 2)
    pan = 0.6
    L = 0.45 * L + 0.55 * bass + 0.32 * arp * (1 - pan / 2) + 0.12 * hat
    R = 0.45 * R + 0.55 * bass + 0.32 * arp * (pan / 2 + 0.5) + 0.12 * hat
    # enkel rumsklang: några dämpade ekon
    for d, g in ((0.11, 0.22), (0.23, 0.14), (0.37, 0.08)):
        k = int(d * SR)
        L = L + g * np.roll(R, k)
        R = R + g * np.roll(L, k)
    return L, R


def music(seconds):
    cycles = int(np.ceil(seconds / LOOP))
    parts = [music_loop(c) for c in range(cycles)]
    L = np.concatenate([p[0] for p in parts])[: int(seconds * SR)]
    R = np.concatenate([p[1] for p in parts])[: int(seconds * SR)]
    fade = np.minimum(1, t_axis(seconds) / 3.0)
    write("music.wav", L * fade, R * fade)


# ---------------------------------------------------------------- effekter


def whoosh(sec, f0, f1, gain=1.0):
    t = t_axis(sec)
    nz = rng.standard_normal(len(t))
    # bredden på medelvärdet styr ljusheten: svep från mörkt till ljust och tillbaka
    bright = np.interp(t, [0, sec * 0.6, sec], [f0, f1, f0])
    y = lowpass(nz, SR / bright) - lowpass(nz, SR / (bright * 3))
    env = np.sin(np.pi * t / sec) ** 2
    return y * env * gain


def bell(freqs, sec, decay):
    t = t_axis(sec)
    y = np.zeros_like(t)
    for i, (f, start) in enumerate(freqs):
        tt = np.clip(t - start, 0, None)
        on = t >= start
        y += on * (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt * 14)) * np.exp(-tt * decay)
    return y * np.minimum(1, t / 0.003)


def effects():
    # utskick: luftigt svep med svag stigande ton
    t = t_axis(0.5)
    rise = 0.18 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, 0.5], [520, 880])) / SR) * np.sin(np.pi * t / 0.5) ** 2
    write("send.wav", whoosh(0.5, 400, 3500) + rise)
    # meddelandet når fram: mjukt "tock"
    t = t_axis(0.25)
    tock = (np.sin(2 * np.pi * 740 * t) + 0.4 * np.sin(2 * np.pi * 1480 * t)) * np.exp(-t * 28) * np.minimum(1, t / 0.002)
    write("arrive.wav", tock)
    # svar når fram: två toner uppåt
    write("reply.wav", bell([(hz(76), 0), (hz(83), 0.09)], 0.9, 6))
    # scenbyte: mörkt, lugnt svep
    write("scene.wav", whoosh(0.9, 120, 1200, 0.8))
    # VALID: tre toner i dur
    write("valid.wav", bell([(hz(72), 0), (hz(76), 0.1), (hz(79), 0.2), (hz(84), 0.3)], 1.6, 3.5))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=240, help="musikens längd, minst videons längd")
    a = ap.parse_args()
    music(a.seconds)
    effects()
    print(f"skrev {OUT}")
