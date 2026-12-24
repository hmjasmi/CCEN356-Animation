"""
Original, royalty-free synthesized background music for the Chapter 1
Encapsulation animation (24.0 s, 44.1 kHz, 16-bit stereo WAV, 120 BPM).

Cohesive with /workspace/arp-manim/make_audio.py (same 120 BPM friendly
educational synth vibe), intentionally warmer, softer, and less fatiguing
for lecture playback, with tasteful musical chime cues synced to each
encapsulation wrap, switch/router hop, and decapsulation unwrap.

Usage:  python make_audio.py [out.wav]    (default: encap_music.wav)
"""

import sys
import wave
import numpy as np

SR = 44_100
BPM = 120.0
BEAT = 60.0 / BPM          # 0.500 s
STEP = BEAT / 4            # 0.125 s (16th note)
DURATION = 24.0            # 12 bars at 120 BPM
N = int(round(SR * DURATION))
PEAK_DB = -1.5

rng = np.random.default_rng(356)


def midi_hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def lowpass_1pole(sig, cutoff_hz):
    """Simple smooth one-pole low-pass filter for warm lecture-friendly tone."""
    rc = 1.0 / (2.0 * np.pi * cutoff_hz)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    out = np.empty_like(sig)
    y = 0.0
    for i in range(len(sig)):
        y += alpha * (sig[i] - y)
        out[i] = y
    return out


def sine(freq, n):
    t = np.arange(n) / SR
    return np.sin(2.0 * np.pi * freq * t)


def triangle(freq, n, detune_cents=0.0):
    t = np.arange(n) / SR
    f = freq * 2.0 ** (detune_cents / 1200.0)
    phase = (f * t) % 1.0
    return 4.0 * np.abs(phase - 0.5) - 1.0


def soft_pluck(freq, dur_s, brightness=0.35):
    """Warm Rhodes/marimba-like pluck: fundamental sine + gentle triangle harmonic."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.008)) * np.exp(-t / (dur_s * 0.36))
    sig = 0.72 * sine(freq, n) + brightness * 0.28 * triangle(freq * 2.0, n)
    return sig * env


def warm_pad_chord(midi_notes, dur_s):
    """Soft detuned triangle + sine pad for a calm classroom-friendly bed."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    attack = np.clip(t / 0.22, 0.0, 1.0)
    release = np.clip((dur_s - t) / 0.35, 0.0, 1.0)
    env = attack * release
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.55 * sine(f, n) + 0.22 * triangle(f, n, -4.0) + 0.22 * triangle(f, n, +4.0)
    return (sig / max(len(midi_notes), 1)) * env


def chime(midi_notes, dur_s=0.45):
    """Crisp, delicate bell/chime cue synced to encapsulation/decapsulation steps."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.28))
    sig = np.zeros(n)
    for idx, m in enumerate(midi_notes):
        f = midi_hz(m)
        # subtle shimmer overtone
        sig += (0.75 * sine(f, n) + 0.25 * sine(f * 2.0, n) * np.exp(-t * 14.0)) * (0.9 ** idx)
    return (sig / max(len(midi_notes), 1)) * env


def soft_kick():
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    f = 48.0 + 75.0 * np.exp(-t * 26.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 11.0) * 0.85


def soft_tick(accent=False):
    n = int(0.035 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-t * (55.0 if accent else 90.0)) * (0.14 if accent else 0.08)


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# Warm uplifting progression in C major / A minor (12 bars = 24.0 s)
CHORDS = {
    "C":   ([60, 64, 67, 71], 48),
    "G":   ([59, 62, 67, 71], 43),
    "Am":  ([57, 60, 64, 69], 45),
    "F":   ([57, 60, 65, 69], 41),
    "Dm7": ([57, 60, 62, 65], 50),
}
PROG = [
    "C", "G", "Am", "F",        # bars 0-3  (0-8 s: encapsulation down)
    "C", "G", "Dm7", "G",       # bars 4-7  (8-16 s: wire, switch, router)
    "Am", "F", "C", "C",        # bars 8-11 (16-24 s: decapsulation & delivered!)
]
ARP_IDX = [0, 1, 2, 3, 2, 1, 2, 3]  # 8th-note gentle arpeggio


def build():
    buf = np.zeros((N, 2), dtype=np.float64)

    # 1. Warm harmonic pad bed (one chord per 2-second bar)
    for bar, name in enumerate(PROG):
        notes, root = CHORDS[name]
        t_bar = bar * 2.0
        pad = warm_pad_chord(notes, 2.05)
        place(buf, t_bar, pad, gain=0.22, pan=0.0)

        # Gentle sub-bass on beats 1 & 3
        for b_off, g in ((0.0, 0.28), (1.0, 0.20)):
            bn = int(0.65 * SR)
            t = np.arange(bn) / SR
            bass = (0.75 * sine(midi_hz(root), bn) + 0.25 * triangle(midi_hz(root), bn))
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

        # Soft kick on beats 1 and 3 (and light beat 2/4 pulse in middle bars)
        if not outro:
            if st in (0, 8):
                place(buf, t0, soft_kick(), gain=0.34, pan=0.0)
            if st % 2 == 0:
                place(buf, t0, soft_tick(accent=(st % 4 == 2)), gain=0.45,
                      pan=0.22 if (st % 4 == 0) else -0.22)

        # Mellow plucked arpeggio on 8th notes
        if st % 2 == 0 and not outro:
            note = notes[ARP_IDX[(st // 2) % len(ARP_IDX)]] + (12 if bar in (4, 5, 6, 7) else 0)
            plk = soft_pluck(midi_hz(note), 0.28, brightness=0.25)
            pan = -0.28 if (st // 2) % 2 == 0 else 0.28
            place(buf, t0, plk, gain=0.18, pan=pan)

    # 3. Synced educational cue chimes matching encap_scene.py timestamps exactly!
    cues = [
        # Encapsulation down (ascending gentle intervals)
        (0.80,  [72],             0.42, 0.32, -0.25),  # Application: message M
        (2.50,  [74],             0.42, 0.32, -0.25),  # Transport: + Ht
        (4.50,  [76],             0.42, 0.32, -0.25),  # Network: + Hn
        (6.50,  [79],             0.45, 0.34, -0.25),  # Link: + Hl
        (8.50,  [72, 79],         0.38, 0.28, -0.15),  # Physical: bits on wire
        # Intermediate hops
        (10.00, [76, 81],         0.40, 0.30, -0.10),  # Switch (L2)
        (12.00, [74, 79],         0.40, 0.30,  0.10),  # Router inspects Hn (L3)
        (13.45, [76, 83],         0.40, 0.30,  0.10),  # Router wraps new Hl'
        # Decapsulation up (gentle bright chimes)
        (15.50, [79],             0.42, 0.32,  0.25),  # Dest Link: - Hl'
        (17.00, [76],             0.42, 0.32,  0.25),  # Dest Network: - Hn
        (18.50, [74],             0.42, 0.32,  0.25),  # Dest Transport: - Ht
        (20.00, [72, 76, 79, 84], 0.85, 0.38,  0.00),  # Delivered ✓ major chord!
    ]
    for ts, mnotes, dur, g, pan in cues:
        place(buf, ts, chime(mnotes, dur), gain=g, pan=pan)

    # Smooth fade-in (0.25 s) and fade-out (0.80 s) for seamless looping
    fi = int(0.25 * SR)
    fo = int(0.80 * SR)
    buf[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # Gentle soft-clip & normalize to PEAK_DB (-1.5 dBFS)
    buf = np.tanh(buf * 1.05)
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
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/workspace/encap-manim/encap_music.wav"
    audio = build()
    save_wav(out_path, audio)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-12)
    peak_db = 20.0 * np.log10(np.max(np.abs(audio)) + 1e-12)
    print(f"Wrote {out_path} ({DURATION:.1f}s, {SR}Hz stereo) | peak={peak_db:.2f} dBFS, rms={rms_db:.2f} dBFS")
