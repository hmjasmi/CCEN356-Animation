"""
make_audio.py — Original royalty-free synthesized soundtrack for
CCEN 356 Chapter 1: Throughput and the bottleneck link (Section 1.4.4).

Key: D minor · 110 BPM · 24.0 s seamless loop (11 bars x 4 beats x 0.5455 s)
44.1 kHz 16-bit stereo PCM · peak -1.5 dBFS · zero clipping

Driving, crisp synth pulse: sixteenth-note saw pulse bass, tight electronic
drums, bright minor-key stab chords. Subtle bit-flow ticks while bits flow;
a low tension/warning pulse while the queue builds up before Rc (Rs > Rc);
clean major-tinged resolution chord on the bottleneck link definition card.

Sync cues (scene timeline):
  2.30  scenario 1 (Rs < Rc) begins
  2.95+ bit-flow ticks, scenario 1 (smooth flow)
  6.45  scenario 1 result: average end-end throughput = min(Rc, Rs) = Rs
  9.63  scenario 2 (Rs > Rc) begins
  9.8+  bit-flow ticks, scenario 2
 12.30  queue starts building before Rc -> tension pulse begins
 14.55  scenario 2 result: average end-end throughput = min(Rc, Rs) = Rc
 17.40  bottleneck link definition card -> resolution chord
 21.90  reset to intro
"""
import sys
import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(DURATION * SR))
BPM = 110.0
BEAT = 60.0 / BPM          # 0.54545 s
STEP = BEAT / 4.0          # sixteenth
PEAK_DB = -1.5

rng = np.random.default_rng(356110)


def midi_hz(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def tarr(n):
    return np.arange(n) / SR


def saw(freq, n):
    t = tarr(n)
    return 2.0 * ((freq * t) % 1.0) - 1.0


def square(freq, n):
    t = tarr(n)
    return np.sign(np.sin(2 * np.pi * freq * t))


def sine(freq, n):
    return np.sin(2 * np.pi * freq * tarr(n))


def lowpass_simple(x, alpha):
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += alpha * (x[i] - acc)
        y[i] = acc
    return y


def pulse_bass(freq, dur_s):
    n = int(dur_s * SR)
    t = tarr(n)
    env = (1 - np.exp(-t / 0.003)) * np.exp(-t / (dur_s * 0.55))
    sig = 0.6 * saw(freq, n) + 0.4 * square(freq, n)
    sig = lowpass_simple(sig, 0.22)
    return sig * env


def stab(midis, dur_s):
    n = int(dur_s * SR)
    t = tarr(n)
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.35))
    sig = np.zeros(n)
    for m in midis:
        f = midi_hz(m)
        sig += 0.5 * saw(f, n) + 0.3 * saw(f * 1.004, n) + 0.2 * square(f * 0.5, n)
    sig = lowpass_simple(sig / len(midis), 0.35)
    return sig * env


def pad(midis, dur_s):
    n = int(dur_s * SR)
    t = tarr(n)
    env = np.clip(t / 0.25, 0, 1) * np.clip((dur_s - t) / 0.35, 0, 1)
    sig = np.zeros(n)
    for m in midis:
        f = midi_hz(m)
        sig += sine(f, n) + 0.3 * saw(f, n)
    return lowpass_simple(sig / len(midis), 0.18) * env


def kick():
    n = int(0.22 * SR)
    t = tarr(n)
    f = 42 + 110 * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 14) * 0.95


def snare():
    n = int(0.14 * SR)
    t = tarr(n)
    noise = rng.standard_normal(n)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
    return (0.55 * noise * np.exp(-t * 26) + 0.45 * body) * 0.55


def hat(open_=False):
    n = int((0.12 if open_ else 0.035) * SR)
    t = tarr(n)
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-t * (28 if open_ else 110)) * 0.16


def bit_tick(hi=False):
    n = int(0.028 * SR)
    t = tarr(n)
    f = 2600 if hi else 1900
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 150) * 0.5


def tension_pulse():
    """Low warning pulse (minor second beating) used while the queue builds."""
    n = int(0.30 * SR)
    t = tarr(n)
    env = (1 - np.exp(-t / 0.01)) * np.exp(-t * 7)
    f = midi_hz(50)  # D3
    sig = np.sin(2 * np.pi * f * t) + 0.7 * np.sin(2 * np.pi * f * (2 ** (1 / 12)) * t)
    return sig * env * 0.5


def resolve_chord(midis, dur_s=2.2):
    n = int(dur_s * SR)
    t = tarr(n)
    env = (1 - np.exp(-t / 0.02)) * np.exp(-t / 0.9)
    sig = np.zeros(n)
    for m in midis:
        f = midi_hz(m)
        sig += np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
    shimmer = np.sin(2 * np.pi * midi_hz(midis[-1] + 12) * t) * np.exp(-t * 2.5) * 0.25
    return (sig / len(midis) + shimmer) * env


def chime(midis, dur_s=0.5):
    n = int(dur_s * SR)
    t = tarr(n)
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.35))
    sig = sum(np.sin(2 * np.pi * midi_hz(m) * t) * (0.8 ** k) for k, m in enumerate(midis))
    return sig / len(midis) * env


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf) or i < 0:
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# D minor progression, 11 bars (24.0 s @ 110 BPM)
CHORDS = {
    "Dm": ([62, 65, 69], 38),
    "Bb": ([62, 65, 70], 34),
    "Gm": ([62, 67, 70], 43),
    "A":  ([61, 64, 69], 45),
    "C":  ([60, 64, 67], 36),
    "F":  ([60, 65, 69], 41),
}
PROG = [
    "Dm", "Dm", "Bb", "C",     # bars 0-3 : intro + scenario 1 (Rs < Rc)
    "Gm", "A", "Dm", "Dm",     # bars 4-7 : scenario 1 result, scenario 2, queue builds
    "Bb", "Gm", "A",           # bars 8-10: bottleneck definition, reset
]
BAR = 4 * BEAT


def build():
    buf = np.zeros((N, 2), dtype=np.float64)
    for bar, name in enumerate(PROG):
        bt = bar * BAR
        notes, root = CHORDS[name]
        tension = 12.3 <= bt < 17.4 or (bar in (6, 7))
        place(buf, bt, pad(notes, BAR + 0.1), gain=0.13)
        pattern = [0, 0, 12, 0, 7, 0, 12, 0, 0, 0, 12, 0, 7, 10, 12, 7]
        for s in range(16):
            f = midi_hz(root + pattern[s])
            place(buf, bt + s * STEP, pulse_bass(f, STEP * 0.95), gain=0.20 if s % 4 == 0 else 0.14)
        for b in range(4):
            t = bt + b * BEAT
            place(buf, t, kick(), gain=0.42)
            if b in (1, 3):
                place(buf, t, snare(), gain=0.40)
            place(buf, t + BEAT / 2, hat(open_=(b == 3)), gain=0.5, pan=0.2)
            place(buf, t, hat(), gain=0.35, pan=-0.15)
        for off in (1.5, 3.5):
            place(buf, bt + off * BEAT, stab(notes, BEAT * 0.6), gain=0.10, pan=-0.25 if off < 2 else 0.25)

    # bit-flow ticks: scenario 1 (Rs < Rc, smooth), scenario 2 (Rs > Rc)
    t = 3.0
    while t < 8.9:
        place(buf, t, bit_tick(False), gain=0.16, pan=-0.35 + 0.7 * ((t - 3.0) / 5.9))
        t += 1.0 / 1.35
    t = 9.8
    while t < 16.6:
        place(buf, t, bit_tick(True), gain=0.15, pan=-0.35 + 0.7 * ((t - 9.8) / 6.8))
        t += 1.0 / 2.5

    # result reveals
    place(buf, 6.45, chime([74, 77, 81], 0.6), gain=0.30)
    place(buf, 14.55, chime([69, 74, 77], 0.6), gain=0.30)

    # tension / warning pulse while the queue builds before Rc (12.3 - 16.9 s)
    t = 12.30
    k = 0
    while t < 16.95:
        g = 0.16 + 0.16 * min(1.0, (t - 12.30) / 4.0)
        place(buf, t, tension_pulse(), gain=g, pan=0.0)
        t += BEAT / 2 if k % 4 != 3 else BEAT / 2
        k += 1

    # resolution on the bottleneck link definition card
    place(buf, 17.45, resolve_chord([50, 57, 62, 65, 69, 74], 2.6), gain=0.34)
    place(buf, 17.75, chime([81, 86], 0.8), gain=0.18, pan=0.2)

    # loop fades
    fi = int(0.20 * SR)
    fo = int(0.80 * SR)
    buf[:fi] *= np.linspace(0, 1, fi)[:, None]
    buf[-fo:] *= np.linspace(1, 0, fo)[:, None]

    buf = np.tanh(buf * 1.05)
    peak = np.max(np.abs(buf))
    buf *= (10 ** (PEAK_DB / 20.0)) / peak
    return buf


def save_wav(path, buf):
    pcm = np.clip(buf * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch1-throughput-manim/throughput_music.wav"
    a = build()
    save_wav(out, a)
    rms = 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-12)
    pk = 20 * np.log10(np.max(np.abs(a)) + 1e-12)
    print(f"Wrote {out} ({DURATION:.1f}s, {SR}Hz stereo) | peak={pk:.2f} dBFS, rms={rms:.2f} dBFS, clipped={int(np.sum(np.abs(a) >= 0.999))}")
