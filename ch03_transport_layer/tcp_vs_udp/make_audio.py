"""
Original, royalty-free synthesized background music for the Chapter 3
TCP vs UDP animation (24.0 s, 44.1 kHz, 16-bit stereo WAV, 120 BPM).

Key: G major / E minor (warm, distinct from Ch. 1 C-major).
Lecture-friendly synth bed (warm pad + Rhodes/marimba plucked arpeggio +
soft bass + light percussion ticks) with musical cue sounds synced to:
- UDP packet arrivals & muted drop thuds on lost segments (#3, #6)
- TCP 3-way handshake ascending motif (SYN -> SYNACK -> ACK -> ESTAB)
- TCP #3 drop thud
- Triple duplicate ACK pings (dup #1, #2, #3)
- Crisp fast retransmit chime + cumulative ACK 7 flourish
- Final 8/8 delivered G-major 9th resolution chord

Usage:  python make_audio.py [out.wav]    (default: tcp_udp_music.wav)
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

rng = np.random.default_rng(3563)


def midi_hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def lowpass_1pole(sig, cutoff_hz):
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


def soft_pluck(freq, dur_s, brightness=0.32):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.007)) * np.exp(-t / (dur_s * 0.36))
    sig = 0.74 * sine(freq, n) + brightness * 0.26 * triangle(freq * 2.0, n)
    return sig * env


def warm_pad_chord(midi_notes, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    attack = np.clip(t / 0.24, 0.0, 1.0)
    release = np.clip((dur_s - t) / 0.36, 0.0, 1.0)
    env = attack * release
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.56 * sine(f, n) + 0.22 * triangle(f, n, -4.5) + 0.22 * triangle(f, n, +4.5)
    return (sig / max(len(midi_notes), 1)) * env


def chime(midi_notes, dur_s=0.45):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.28))
    sig = np.zeros(n)
    for idx, m in enumerate(midi_notes):
        f = midi_hz(m)
        sig += (0.76 * sine(f, n) + 0.24 * sine(f * 2.0, n) * np.exp(-t * 14.0)) * (0.9 ** idx)
    return (sig / max(len(midi_notes), 1)) * env


def drop_thud(dur_s=0.22):
    """Soft muted downward pitch-drop thud for a lost packet."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    f = 155.0 * np.exp(-t * 7.5) + 52.0
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t * 14.0)
    return np.sin(phase) * env * 0.85


def dup_ping(step_idx=0, dur_s=0.24):
    """Gentle alert ping for duplicate ACKs (subtle pitch lift on #3)."""
    m = 74 if step_idx < 2 else 79  # D5, D5, G5
    return chime([m, m + 7], dur_s=dur_s)


def soft_kick():
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    f = 46.0 + 72.0 * np.exp(-t * 26.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 11.0) * 0.82


def soft_tick(accent=False):
    n = int(0.032 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-t * (55.0 if accent else 92.0)) * (0.13 if accent else 0.07)


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i < 0 or i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i : i + len(sig), 0] += sig * gain * lg
    buf[i : i + len(sig), 1] += sig * gain * rg


def main(out_path="tcp_udp_music.wav"):
    mix = np.zeros((N, 2), dtype=np.float64)

    # 12-bar chord progression in G major / E minor (2.0 s per bar)
    # Warm, uplifting educational progression that loops seamlessly back to Gmaj7
    chords = [
        # Bars 0-2 (0-6 s): UDP burst — Gmaj7 -> Em7 -> Cmaj7
        ([55, 59, 62, 66], 43),   # Gmaj7
        ([52, 55, 59, 62], 40),   # Em7
        ([48, 52, 55, 59], 36),   # Cmaj7
        # Bars 3-4 (6-10 s): TCP 3-way handshake — D6 -> Gmaj7
        ([50, 54, 57, 62], 38),   # D
        ([55, 59, 62, 66], 43),   # Gmaj7
        # Bars 5-7 (10-16 s): TCP loss & 3 dup ACKs — Em7 -> Cmaj7 -> Am7
        ([52, 55, 59, 62], 40),   # Em7
        ([48, 52, 55, 59], 36),   # Cmaj7
        ([45, 48, 52, 55], 45),   # Am7
        # Bars 8-9 (16-20 s): Fast retransmit & cumulative ACK 7 — Dadd9 -> Gmaj7
        ([50, 54, 57, 64], 38),   # Dadd9
        ([55, 59, 62, 66], 43),   # Gmaj7
        # Bars 10-11 (20-24 s): Summary & smooth loop back — Cmaj7 -> D6
        ([48, 52, 55, 59], 36),   # Cmaj7
        ([50, 54, 57, 62], 38),   # D6 -> resolves to Gmaj7 at t=0
    ]

    # 1. Warm pad + gentle bass + plucked arpeggio + light ticks
    arp_pattern = [0, 2, 1, 3, 2, 3, 1, 2]
    for bar_idx, (notes, bass_m) in enumerate(chords):
        bar_t = bar_idx * 2.0

        # Pad
        pad = warm_pad_chord(notes, 2.05)
        place(mix, bar_t, pad, gain=0.14, pan=0.0)

        # Gentle bass on beats 1 and 3
        for beat_off, g in [(0.0, 0.24), (1.0, 0.17)]:
            b_sig = soft_pluck(midi_hz(bass_m), 0.72, brightness=0.15)
            place(mix, bar_t + beat_off, b_sig, gain=g, pan=-0.08)

        # Light Rhodes/marimba arpeggio (8th notes)
        for step_i, note_idx in enumerate(arp_pattern):
            t_s = bar_t + step_i * 0.25
            m = notes[note_idx] + 12
            pan = -0.25 + 0.50 * (step_i / 7.0)
            p_sig = soft_pluck(midi_hz(m), 0.34, brightness=0.30)
            place(mix, t_s, p_sig, gain=0.11 if step_i % 2 == 0 else 0.08, pan=pan)

        # Soft pulse: kick on beat 1 & 3, subtle ticks on offbeats
        place(mix, bar_t + 0.0, soft_kick(), gain=0.16, pan=0.0)
        place(mix, bar_t + 1.0, soft_kick(), gain=0.12, pan=0.0)
        for eighth in range(8):
            place(mix, bar_t + eighth * 0.25, soft_tick(accent=(eighth % 2 == 1)), gain=0.22, pan=0.12)

    # 2. Synced Educational Event Cues (matching tcp_udp_scene.py timeline)
    # UDP arrivals (#1, #2, #4, #5, #7, #8) — soft ascending G-major plucks
    udp_arrivals = [
        (1.48, 67), (2.08, 69),   # #1, #2
        (3.38, 71), (3.98, 74),   # #4, #5
        (5.26, 76), (5.86, 79),   # #7, #8
    ]
    for t_s, m in udp_arrivals:
        place(mix, t_s, soft_pluck(midi_hz(m), 0.32, brightness=0.45), gain=0.20, pan=0.20)

    # UDP lost segments (#3, #6) — soft muted downward thud
    place(mix, 2.55, drop_thud(0.24), gain=0.28, pan=0.0)
    place(mix, 4.45, drop_thud(0.24), gain=0.28, pan=0.0)

    # TCP 3-way handshake ascending motif (SYN -> SYNACK -> ACK -> ESTAB)
    place(mix, 6.75, chime([67], 0.35), gain=0.16, pan=-0.15)       # SYN
    place(mix, 7.55, chime([71], 0.35), gain=0.16, pan=0.15)        # SYNACK
    place(mix, 8.35, chime([74], 0.35), gain=0.16, pan=-0.10)       # ACK
    place(mix, 9.05, chime([67, 71, 74, 79], 0.65), gain=0.22, pan=0.0)  # ESTAB

    # TCP #1, #2 arrival chimes
    place(mix, 10.35, chime([71], 0.28), gain=0.16, pan=0.20)
    place(mix, 11.18, chime([74], 0.28), gain=0.16, pan=0.20)

    # TCP #3 LOST thud
    place(mix, 11.88, drop_thud(0.26), gain=0.30, pan=0.0)

    # 3 Duplicate ACKs (gentle triple-ping)
    place(mix, 12.95, dup_ping(0), gain=0.19, pan=-0.18)
    place(mix, 13.92, dup_ping(1), gain=0.20, pan=-0.18)
    place(mix, 14.88, dup_ping(2), gain=0.23, pan=-0.18)

    # Fast retransmit #3 arrives + Cumulative ACK 7 shimmer!
    place(mix, 16.65, chime([74, 79, 83], 0.55), gain=0.24, pan=0.15)
    place(mix, 17.35, chime([79, 86], 0.50), gain=0.18, pan=-0.15)

    # #7, #8 arrivals + Celebratory 8/8 delivered Gmaj9 chord
    place(mix, 18.85, chime([79], 0.30), gain=0.17, pan=0.20)
    place(mix, 19.65, chime([81], 0.30), gain=0.17, pan=0.20)
    place(mix, 20.10, chime([67, 71, 74, 78, 81], 0.90), gain=0.25, pan=0.0)

    # Warm master low-pass to keep it silky and non-fatiguing in lecture
    mix[:, 0] = lowpass_1pole(mix[:, 0], 5600.0)
    mix[:, 1] = lowpass_1pole(mix[:, 1], 5600.0)

    # Smooth 40 ms fade-in & 80 ms fade-out for clickless loop seam
    fi = int(0.04 * SR)
    fo = int(0.08 * SR)
    mix[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # Normalize to -1.5 dBFS peak
    peak = np.max(np.abs(mix))
    target = 10.0 ** (PEAK_DB / 20.0)
    if peak > 0:
        mix *= target / peak

    pcm = np.clip(np.round(mix * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    rms_db = 20.0 * np.log10(np.sqrt(np.mean(mix ** 2)) + 1e-12)
    peak_db = 20.0 * np.log10(np.max(np.abs(mix)) + 1e-12)
    print(f"Wrote {out_path}: {DURATION:.2f}s, {SR} Hz stereo, peak={peak_db:.2f} dBFS, rms={rms_db:.2f} dBFS")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "tcp_udp_music.wav"
    main(out)
