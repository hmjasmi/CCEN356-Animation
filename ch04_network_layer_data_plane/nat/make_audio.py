"""
Original royalty-free synthesized soundtrack for the Chapter 4 NAT animation
(CCEN 356 Computer Networks, Lecture 14, Section 4.3.3).

Key: A major / F# minor | Tempo: 120 BPM | Duration: 24.0 s seamless loop
Voices: clean electric piano (FM tine), synth pulse (16th-note arpeggio),
soft sub bass, light percussion, step cue bells.
Output: /workspace/ch4-nat-manim/nat_music.wav (44.1 kHz, 16-bit stereo PCM)
Peak normalized to -1.50 dBFS, zero clipping.
"""

import sys
import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(DURATION * SR))
BPM = 120.0
BEAT = 60.0 / BPM
STEP = BEAT / 4.0
PEAK_DB = -1.50

rng = np.random.default_rng(4356)


def midi_hz(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def epiano(freq, dur_s, vel=1.0):
    """Clean electric-piano tone: FM with a decaying modulation index (tine)."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    idx = (1.6 * vel) * np.exp(-t / 0.22) + 0.15
    mod = np.sin(2 * np.pi * freq * t)
    tone = np.sin(2 * np.pi * freq * t + idx * mod)
    tine = 0.18 * np.sin(2 * np.pi * freq * 7.0 * t) * np.exp(-t / 0.05)
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.45))
    rel = np.clip((dur_s - t) / 0.05, 0.0, 1.0)
    return (tone + tine) * env * rel


def pulse(freq, dur_s, duty=0.25):
    """Soft synth pulse (band-limited-ish by gentle low-pass via smoothing)."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    ph = (freq * t) % 1.0
    sq = np.where(ph < duty, 1.0, -1.0)
    k = np.ones(6) / 6.0
    sq = np.convolve(sq, k, mode="same")
    env = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / 0.09)
    return sq * env


def pad_chord(midis, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = np.clip(t / 0.30, 0, 1) * np.clip((dur_s - t) / 0.40, 0, 1)
    sig = np.zeros(n)
    for m in midis:
        f = midi_hz(m)
        sig += np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t + 0.3)
    return sig / len(midis) * env


def bass(freq, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    sig = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * 2 * freq * t)
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / 0.30)
    return sig * env


def bell(midis, dur_s=0.5):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / (dur_s * 0.30))
    sig = np.zeros(n)
    for i, m in enumerate(midis):
        f = midi_hz(m)
        sig += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 10)) * (0.85 ** i)
    return sig / max(len(midis), 1) * env


def kick():
    n = int(0.20 * SR)
    t = np.arange(n) / SR
    f = 48.0 + 80.0 * np.exp(-t * 28.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 14.0)


def hat(accent=False):
    n = int(0.035 * SR)
    t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    nz = np.diff(nz, prepend=0.0)
    return nz * np.exp(-t * (60 if accent else 100)) * (0.12 if accent else 0.07)


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# 12 bars x 2.0 s = 24.0 s. A major / F# minor.
CHORDS = {
    "A":    ([57, 61, 64, 68], 45),   # Amaj7
    "F#m":  ([54, 57, 61, 64], 42),   # F#m7
    "D":    ([54, 57, 62, 66], 38),   # Dmaj7
    "E":    ([56, 59, 62, 66], 40),   # E7
    "Bm":   ([54, 57, 59, 62], 47),   # Bm7
    "C#m":  ([56, 59, 61, 64], 37),   # C#m7
}
PROG = [
    "A", "F#m", "D", "E",       # intro + step 1
    "F#m", "Bm", "D", "E",      # step 2 + reply
    "C#m", "F#m", "D", "E",     # step 3 + step 4
]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)

    for bar, name in enumerate(PROG):
        notes, root = CHORDS[name]
        tb = bar * 2.0
        place(buf, tb, pad_chord(notes, 2.05), gain=0.16)
        # electric piano: chord stab on beat 1, softer voicing on the "and" of beat 3
        for j, m in enumerate(notes):
            place(buf, tb, epiano(midi_hz(m), 1.3, 0.9), gain=0.13, pan=-0.25 + 0.16 * j)
            place(buf, tb + 1.25, epiano(midi_hz(m + 12), 0.7, 0.6), gain=0.06, pan=0.25 - 0.12 * j)
        for off, g in ((0.0, 0.26), (0.75, 0.16), (1.0, 0.22), (1.5, 0.16)):
            place(buf, tb + off, bass(midi_hz(root), 0.5), gain=g)

    steps_total = int(DURATION / STEP)
    for s in range(steps_total):
        t0 = s * STEP
        bar = min(s // 16, len(PROG) - 1)
        st = s % 16
        notes, _ = CHORDS[PROG[bar]]
        tail = t0 >= 22.5
        if not tail:
            if st in (0, 6, 8, 14):
                place(buf, t0, kick(), gain=0.30)
            if st % 2 == 1:
                place(buf, t0, hat(accent=(st % 4 == 3)), gain=0.40, pan=0.3 if st % 4 == 1 else -0.3)
            note = notes[ARP[s % len(ARP)]] + 12 + (12 if bar >= 8 else 0)
            place(buf, t0, pulse(midi_hz(note), 0.12), gain=0.07, pan=-0.35 if s % 2 == 0 else 0.35)

    # Cue bells aligned to scene events
    cues = [
        (1.50,  [69],             0.45, 0.26,  0.30),   # step 1 host sends datagram
        (5.30,  [73, 76],         0.50, 0.28, -0.30),   # step 2 outgoing rewrite
        (6.30,  [76],             0.40, 0.22, -0.10),   # table updated
        (10.20, [69, 73],         0.50, 0.26,  0.30),   # reply from server
        (13.20, [71, 74],         0.50, 0.28,  0.20),   # step 3 reply arrives
        (16.70, [73, 76, 81],     0.70, 0.30, -0.20),   # step 4 incoming rewrite
        (20.40, [69, 64],         0.60, 0.22,  0.00),   # reset
    ]
    for ts, ms, dur, g, pan in cues:
        place(buf, ts, bell(ms, dur), gain=g, pan=pan)

    fi = int(0.20 * SR)
    fo = int(0.70 * SR)
    buf[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    buf = np.tanh(buf * 1.02)
    peak = np.max(np.abs(buf))
    buf *= (10.0 ** (PEAK_DB / 20.0)) / peak
    return buf


def save_wav(path, buf):
    pcm = np.clip(np.round(buf * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


if __name__ == "__main__":
    audio = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch4-nat-manim/nat_music.wav"
    save_wav(out, audio)
    with wave.open(out) as wf:
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
        print(f"{out}: {wf.getnframes()/wf.getframerate():.3f} s, {wf.getframerate()} Hz, {wf.getnchannels()} ch, {wf.getsampwidth()*8}-bit")
    peak_db = 20 * np.log10(np.max(np.abs(pcm.astype(float))) / 32767)
    rms_db = 20 * np.log10(np.sqrt(np.mean((pcm.astype(float) / 32767) ** 2)))
    print(f"peak={peak_db:.2f} dBFS rms={rms_db:.2f} dBFS clipped_samples={int(np.sum(np.abs(pcm.astype(int)) >= 32767))}")
