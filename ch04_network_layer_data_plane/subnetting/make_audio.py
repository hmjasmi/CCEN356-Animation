"""
Original royalty-free synthesized background music for Chapter 4 Subnetting (/26)
animation (CCEN 356 Computer Networks).

Key: F major / D minor | Tempo: 120 BPM | Duration: 24.0 s seamless loop
Output: /workspace/ch4-subnet-manim/subnet_music.wav (44.1 kHz, 16-bit stereo PCM)
Peak normalized to -1.5 dBFS with zero clipping.
"""

import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(DURATION * SR))
BPM = 120.0
BEAT = 60.0 / BPM          # 0.5 s
STEP = BEAT / 4.0          # 0.125 s (16th note)
PEAK_DB = -1.5

rng = np.random.default_rng(4026)


def midi_hz(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def sine(freq, n):
    t = np.arange(n) / SR
    return np.sin(2.0 * np.pi * freq * t)


def triangle(freq, n, detune_cents=0.0):
    t = np.arange(n) / SR
    f = freq * (2.0 ** (detune_cents / 1200.0))
    phase = (f * t) % 1.0
    return 4.0 * np.abs(phase - 0.5) - 1.0


def soft_pluck(freq, dur_s, brightness=0.30):
    """Warm Rhodes/marimba-like pluck: fundamental sine + gentle triangle harmonic."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / (dur_s * 0.36))
    sig = 0.74 * sine(freq, n) + brightness * 0.26 * triangle(freq * 2.0, n)
    return sig * env


def warm_pad_chord(midi_notes, dur_s):
    """Soft detuned triangle + sine pad for a calm lecture-friendly bed."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    attack = np.clip(t / 0.24, 0.0, 1.0)
    release = np.clip((dur_s - t) / 0.38, 0.0, 1.0)
    env = attack * release
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.56 * sine(f, n) + 0.22 * triangle(f, n, -4.5) + 0.22 * triangle(f, n, +4.5)
    return (sig / max(len(midi_notes), 1)) * env


def chime(midi_notes, dur_s=0.45, shimmer=0.25):
    """Crisp, delicate bell/chime cue synced to subnetting steps."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.28))
    sig = np.zeros(n)
    for idx, m in enumerate(midi_notes):
        f = midi_hz(m)
        sig += ((1.0 - shimmer) * sine(f, n) + shimmer * sine(f * 2.0, n) * np.exp(-t * 14.0)) * (0.9 ** idx)
    return (sig / max(len(midi_notes), 1)) * env


def soft_kick():
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    f = 46.0 + 72.0 * np.exp(-t * 26.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 13.0)


def soft_tick(accent=False):
    n = int(0.032 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-t * (58.0 if accent else 95.0)) * (0.13 if accent else 0.075)


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# Warm uplifting progression in F major / D minor (12 bars = 24.0 s)
CHORDS = {
    "F":   ([53, 57, 60, 64], 41),   # Fmaj7
    "C":   ([55, 60, 64, 67], 48),   # C
    "Dm7": ([53, 57, 60, 62], 50),   # Dm7
    "Bb":  ([53, 58, 62, 65], 46),   # Bbmaj7
    "Gm7": ([55, 58, 62, 65], 43),   # Gm7
}
PROG = [
    "F", "C", "Dm7", "Bb",     # bars 0-3  (0-8 s: /24 -> /26 split & 4 subnets)
    "Gm7", "C", "F", "Dm7",    # bars 4-7  (8-16 s: zoom .64/26, -2 reserved, 62 hosts)
    "Bb", "C", "F", "F",       # bars 8-11 (16-24 s: .77 vs .130 practice & smooth loop)
]
ARP_IDX = [0, 1, 2, 3, 2, 1, 3, 2]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)

    # 1. Warm harmonic pad bed + gentle sub-bass
    for bar, name in enumerate(PROG):
        notes, root = CHORDS[name]
        t_bar = bar * 2.0
        pad = warm_pad_chord(notes, 2.06)
        place(buf, t_bar, pad, gain=0.22, pan=0.0)

        for b_off, g in ((0.0, 0.27), (1.0, 0.19)):
            bn = int(0.65 * SR)
            t = np.arange(bn) / SR
            bass = 0.76 * sine(midi_hz(root), bn) + 0.24 * triangle(midi_hz(root), bn)
            bass *= (1.0 - np.exp(-t / 0.015)) * np.exp(-t / 0.35)
            place(buf, t_bar + b_off, bass, gain=g, pan=0.0)

    # 2. Gentle rhythmic pulse & plucked 8th-note arpeggio
    steps_total = int(DURATION / STEP)
    for s in range(steps_total):
        t0 = s * STEP
        bar = min(s // 16, len(PROG) - 1)
        st = s % 16
        notes, _ = CHORDS[PROG[bar]]
        outro = t0 >= 22.0

        if not outro:
            if st in (0, 8):
                place(buf, t0, soft_kick(), gain=0.33, pan=0.0)
            if st % 2 == 0:
                place(
                    buf, t0, soft_tick(accent=(st % 4 == 2)), gain=0.42,
                    pan=0.22 if (st % 4 == 0) else -0.22,
                )

        if st % 2 == 0 and not outro:
            note = notes[ARP_IDX[(st // 2) % len(ARP_IDX)]] + (12 if bar in (4, 5, 6, 7) else 0)
            plk = soft_pluck(midi_hz(note), 0.28, brightness=0.24)
            pan = -0.26 if (st // 2) % 2 == 0 else 0.26
            place(buf, t0, plk, gain=0.18, pan=pan)

    # 3. Synced educational cue chimes matching subnet_scene.py timestamps
    cues = [
        (0.80,  [72],             0.40, 0.28,  0.00, 0.22),  # CIDR /24 structure
        (3.00,  [72, 77],         0.48, 0.34,  0.00, 0.28),  # Borrow 2 bits -> /26 split
        (5.50,  [77],             0.35, 0.30, -0.35, 0.24),  # Subnet 00 (.0/26)
        (6.30,  [79],             0.35, 0.30, -0.12, 0.24),  # Subnet 01 (.64/26)
        (7.10,  [81],             0.35, 0.30,  0.12, 0.24),  # Subnet 10 (.128/26)
        (7.90,  [84],             0.38, 0.32,  0.35, 0.26),  # Subnet 11 (.192/26)
        (9.00,  [77, 81],         0.48, 0.34,  0.00, 0.28),  # Zoom into .64/26 (64 addrs)
        (11.50, [74, 69],         0.40, 0.30, -0.30, 0.14),  # Cross out .64 (network ID)
        (13.00, [72, 67],         0.40, 0.30,  0.30, 0.14),  # Cross out .127 (broadcast)
        (14.50, [77, 81, 84, 89], 0.85, 0.38,  0.00, 0.30),  # 62 usable hosts highlight!
        (17.50, [77, 84],         0.48, 0.34, -0.20, 0.28),  # Practice .77 -> in .64/26
        (19.40, [79, 86],         0.48, 0.34,  0.20, 0.28),  # Practice .130 -> in .128/26
    ]
    for ts, mnotes, dur, g, pan, sh in cues:
        place(buf, ts, chime(mnotes, dur, shimmer=sh), gain=g, pan=pan)

    # Smooth fade-in (0.25 s) and fade-out (0.80 s) for seamless looping
    fi = int(0.25 * SR)
    fo = int(0.80 * SR)
    buf[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # Gentle soft-clip & normalize to PEAK_DB (-1.5 dBFS)
    buf = np.tanh(buf * 1.04)
    peak = np.max(np.abs(buf))
    if peak > 0:
        target = 10.0 ** (PEAK_DB / 20.0)
        buf *= target / peak

    return buf


def save_wav(path, buf):
    pcm = np.clip(buf * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


if __name__ == "__main__":
    audio = build()
    out_path = "/workspace/ch4-subnet-manim/subnet_music.wav"
    save_wav(out_path, audio)
    peak_db = 20.0 * np.log10(np.max(np.abs(audio)) + 1e-12)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-12)
    clipped = int(np.sum(np.abs(audio) >= 0.999))
    print(f"Saved {out_path}: {len(audio)/SR:.3f} s, peak={peak_db:.2f} dBFS, rms={rms_db:.2f} dBFS, clipped={clipped}")
