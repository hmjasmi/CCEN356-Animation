"""
Original royalty-free background music + synced DNS cue chimes
for Chapter 2 DNS Lookup animation (24.0 s, 120 BPM, D major / B minor).

Warm, lecture-friendly synthesis matching the Chapter 1 series feel
(gentle synth pad, soft plucked arpeggio, warm sub-bass, light percussive
ticks, and delicate bell chimes synced to every DNS query, referral,
IP reply, and cache hit).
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

rng = np.random.default_rng(202602)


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


def chime(midi_notes, dur_s=0.45):
    """Delicate crystalline chime synced to DNS query/referral/cache beats."""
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


# Fresh progression in D major / B minor (12 bars = 24.0 s @ 120 BPM)
CHORDS = {
    "D":   ([62, 66, 69, 73], 50),   # Dmaj7
    "A":   ([61, 64, 69, 73], 45),   # A
    "Bm":  ([59, 62, 66, 69], 47),   # Bm7
    "G":   ([59, 62, 67, 71], 43),   # Gmaj7
    "Em7": ([59, 62, 64, 67], 40),   # Em7
}
PROG = [
    "D", "A", "Bm", "G",       # bars 0-3  (0-8 s: intro, recursive query, root)
    "D", "A", "Em7", "A",      # bars 4-7  (8-16 s: TLD, authoritative, cache)
    "G", "A", "Bm", "D",       # bars 8-11 (16-24 s: reply, cache hit, loop)
]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)

    # 1. Warm chord pads + gentle sub-bass + flowing plucked arpeggio
    arp_pattern = [0, 1, 2, 3, 2, 1, 3, 2]
    for bar, cname in enumerate(PROG):
        bar_t = bar * 4.0 * BEAT
        notes, bass_m = CHORDS[cname]

        place(buf, bar_t, warm_pad(notes, 4.0 * BEAT + 0.15), gain=0.17, pan=0.0)
        place(buf, bar_t, soft_bass(midi_hz(bass_m), 2.0 * BEAT), gain=0.22, pan=0.0)
        place(buf, bar_t + 2.0 * BEAT, soft_bass(midi_hz(bass_m), 1.8 * BEAT), gain=0.18, pan=0.0)

        for eighth in range(8):
            m = notes[arp_pattern[eighth]]
            t_note = bar_t + eighth * 0.5 * BEAT
            pan = -0.22 if eighth % 2 == 0 else 0.22
            place(buf, t_note, soft_pluck(midi_hz(m + 12), 0.38), gain=0.10, pan=pan)

        # Subtle lecture-friendly pulse
        for b in range(4):
            bt = bar_t + b * BEAT
            if b in (0, 2):
                place(buf, bt, soft_kick(), gain=0.16, pan=0.0)
            place(buf, bt + 0.5 * BEAT, soft_tick(accent=(b == 1 or b == 3)), gain=0.45, pan=0.12)

    # 2. Synced chime cues matching dns_scene.py milestones
    cues = [
        (2.00,  [74],             0.42, 0.30, -0.25),  # Step 1: Recursive query
        (4.50,  [74, 78],         0.40, 0.28, -0.20),  # Step 2: Query root
        (6.00,  [76],             0.40, 0.28, -0.10),  # Step 3: Root referral (.edu)
        (8.00,  [76, 81],         0.40, 0.28,  0.00),  # Step 4: Query TLD
        (9.50,  [78],             0.40, 0.28,  0.05),  # Step 5: TLD referral (auth)
        (11.50, [78, 81],         0.40, 0.30,  0.20),  # Step 6: Query authoritative
        (13.00, [74, 78, 81],     0.55, 0.34,  0.15),  # Step 7: Type A IP answer!
        (15.30, [74, 81, 86],     0.55, 0.34, -0.15),  # Step 8: Cached + reply to host
        (18.70, [76],             0.38, 0.28,  0.22),  # 2nd host query
        (19.80, [74, 78, 81, 86], 0.85, 0.38,  0.10),  # Instant CACHE HIT chord!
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
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch2-dns-manim/dns_music.wav"
    audio = build()
    save_wav(out_path, audio)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-12)
    peak_db = 20.0 * np.log10(np.max(np.abs(audio)) + 1e-12)
    print(f"Wrote {out_path} ({DURATION:.1f}s, {SR}Hz stereo) | peak={peak_db:.2f} dBFS, rms={rms_db:.2f} dBFS")
