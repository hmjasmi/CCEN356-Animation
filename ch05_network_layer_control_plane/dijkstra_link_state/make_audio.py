"""
Original royalty-free background music + synced Dijkstra step chimes
for Chapter 5 Link-State Routing animation (24.0 s, 120 BPM, A major / F# minor).

Warm, lecture-friendly synthesis matching the CCEN 356 series feel:
gentle synth pad, soft plucked arpeggio, warm sub-bass, light percussive ticks,
and delicate crystalline chimes synced to each Dijkstra iteration and the final
forwarding table reveal.
"""

import sys
import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(SR * DURATION))
BPM = 120.0
BEAT = 60.0 / BPM          # 0.50 s
STEP = BEAT / 4.0          # 0.125 s (16th note)
PEAK_DB = -1.5

rng = np.random.default_rng(202605)


def midi_hz(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def sine(freq, n, detune_cents=0.0):
    f = freq * (2.0 ** (detune_cents / 1200.0))
    t = np.arange(n) / SR
    return np.sin(2.0 * np.pi * f * t)


def triangle(freq, n, detune_cents=0.0):
    f = freq * (2.0 ** (detune_cents / 1200.0))
    t = np.arange(n) / SR
    return 2.0 * np.abs(2.0 * ((f * t) % 1.0) - 1.0) - 1.0


def soft_pluck(freq, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.006)) * np.exp(-t / (dur_s * 0.42))
    sig = (
        0.65 * sine(freq, n)
        + 0.25 * triangle(freq, n, +2.0)
        + 0.10 * sine(freq * 2.0, n) * np.exp(-t * 10.0)
    )
    return sig * env


def warm_pad(midi_notes, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    attack = np.clip(t / 0.30, 0.0, 1.0)
    release = np.clip((dur_s - t) / 0.38, 0.0, 1.0)
    env = attack * release
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.56 * sine(f, n) + 0.22 * triangle(f, n, -3.5) + 0.22 * triangle(f, n, +3.5)
    return (sig / max(len(midi_notes), 1)) * env


def soft_bass(freq, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / (dur_s * 0.65))
    sig = 0.80 * sine(freq, n) + 0.20 * sine(freq * 2.0, n) * np.exp(-t * 6.0)
    return sig * env


def chime(midi_notes, dur_s=0.48):
    """Delicate crystalline chime synced to Dijkstra selection & tree beats."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.30))
    sig = np.zeros(n)
    for idx, m in enumerate(midi_notes):
        f = midi_hz(m)
        sig += (0.76 * sine(f, n) + 0.24 * sine(f * 2.0, n) * np.exp(-t * 14.0)) * (0.9 ** idx)
    return (sig / max(len(midi_notes), 1)) * env


def soft_kick():
    n = int(0.20 * SR)
    t = np.arange(n) / SR
    f = 46.0 + 70.0 * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 12.0) * 0.80


def soft_tick(accent=False):
    n = int(0.032 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-t * (58.0 if accent else 95.0)) * (0.12 if accent else 0.07)


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# 12-bar progression in A major / F# minor (2.0 s/bar = 24.0 s @ 120 BPM)
CHORDS = {
    "A":    ([57, 61, 64, 68], 45),   # Amaj7
    "E":    ([56, 59, 64, 68], 40),   # E
    "F#m7": ([54, 57, 61, 64], 42),   # F#m7
    "D":    ([57, 61, 62, 66], 50),   # Dmaj7
    "Bm7":  ([57, 59, 62, 66], 47),   # Bm7
}

PROGRESSION = [
    "A", "E", "F#m7", "D",
    "A", "F#m7", "Bm7", "E",
    "D", "E", "F#m7", "A",
]

ARP_ORDER = [0, 2, 1, 3, 2, 3, 1, 2]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)

    # 1. Warm pad, sub-bass, plucked arpeggio, and gentle pulse across 12 bars
    for bar_idx, chord_name in enumerate(PROGRESSION):
        bar_t = bar_idx * (4.0 * BEAT)   # 2.0 s per bar
        notes, bass_m = CHORDS[chord_name]

        # Pad
        place(buf, bar_t, warm_pad(notes, 4.0 * BEAT + 0.10), gain=0.22, pan=0.0)

        # Bass on beat 1 and beat 3
        place(buf, bar_t + 0.0 * BEAT, soft_bass(midi_hz(bass_m), 1.9 * BEAT), gain=0.28, pan=-0.05)
        place(buf, bar_t + 2.0 * BEAT, soft_bass(midi_hz(bass_m), 1.8 * BEAT), gain=0.22, pan=0.05)

        # Soft 8th-note plucked arpeggio (gentle stereo shimmer)
        for k, note_idx in enumerate(ARP_ORDER):
            t_note = bar_t + k * (BEAT * 0.5)
            m = notes[note_idx] + 12
            pan = -0.28 if (k % 2 == 0) else 0.28
            vel = 0.16 if (k % 2 == 0) else 0.12
            place(buf, t_note, soft_pluck(midi_hz(m), 0.42), gain=vel, pan=pan)

        # Gentle kick on beats 1 & 3, subtle hi-hat ticks on 8ths
        place(buf, bar_t + 0.0 * BEAT, soft_kick(), gain=0.22, pan=0.0)
        place(buf, bar_t + 2.0 * BEAT, soft_kick(), gain=0.16, pan=0.0)
        for eighth in range(8):
            t_tk = bar_t + eighth * (BEAT * 0.5)
            place(buf, t_tk, soft_tick(accent=(eighth % 2 == 1)), gain=0.16, pan=0.15 if eighth % 2 else -0.15)

    # 2. Synced crystalline chimes matching routing_scene.py milestones
    cues = [
        (1.25,  [76, 81],             0.45, 0.28, -0.20),  # Step 0: Init from u
        (3.55,  [85],                 0.38, 0.24,  0.15),  # Min x circled
        (4.30,  [81, 85],             0.44, 0.30, -0.15),  # Step 1: Add x
        (6.75,  [83],                 0.38, 0.24,  0.15),  # Min y circled
        (7.50,  [81, 85, 88],         0.46, 0.30,  0.00),  # Step 2: Add y
        (9.95,  [85],                 0.38, 0.24, -0.15),  # Min v circled
        (10.70, [81, 88],             0.44, 0.30, -0.10),  # Step 3: Add v
        (12.55, [88],                 0.38, 0.24,  0.10),  # Min w circled
        (13.30, [85, 88],             0.44, 0.30,  0.15),  # Step 4: Add w
        (14.95, [90],                 0.38, 0.24,  0.20),  # Min z circled
        (15.70, [81, 85, 88, 93],     0.65, 0.34,  0.05),  # Step 5: Add z (tree complete!)
        (18.10, [76, 81, 85, 88, 93], 0.90, 0.36,  0.00),  # Forwarding table at u reveal
    ]
    for ts, mnotes, dur, g, pan in cues:
        place(buf, ts, chime(mnotes, dur), gain=g, pan=pan)

    # Smooth fade-in (0.25 s) and fade-out (0.85 s) for seamless looping
    fi = int(0.25 * SR)
    fo = int(0.85 * SR)
    buf[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # Gentle soft-clip & normalize to -1.5 dBFS peak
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
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch5-routing-manim/routing_music.wav"
    audio = build()
    save_wav(out_path, audio)
    peak_db = 20.0 * np.log10(np.max(np.abs(audio)) + 1e-12)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-12)
    clipped = int(np.sum(np.abs(audio) >= 1.0))
    print(f"Saved {out_path} | duration={len(audio)/SR:.3f}s | peak={peak_db:.2f} dBFS | rms={rms_db:.2f} dBFS | clipped={clipped}")
