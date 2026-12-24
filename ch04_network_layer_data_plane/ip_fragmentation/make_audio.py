"""
make_audio.py — Original royalty-free synthesized soundtrack for
CCEN 356 Chapter 4: IP Fragmentation / Reassembly (Section 4.3.1).

Key: D minor / F major · 120 BPM · 24.0 s seamless loop
44.1 kHz 16-bit stereo PCM · peak -1.5 dBFS · zero clipping
Marimba-inspired plucks (slice / reassemble rhythm) + warm pad + soft bass,
with short accents on the split, fragments in flight and reassembly.
"""
import sys
import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(DURATION * SR))
BPM = 120.0
BEAT = 60.0 / BPM          # 0.50 s
PEAK_DB = -1.5

rng = np.random.default_rng(20261224)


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
    """Marimba-inspired pluck: strong fundamental, fast-decaying 4th harmonic, soft mallet knock."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.002)) * np.exp(-t / (dur_s * 0.30))
    knock = rng.standard_normal(n) * np.exp(-t * 260.0) * 0.08
    sig = (
        0.74 * sine(freq, n)
        + 0.20 * sine(freq * 4.0, n) * np.exp(-t * 26.0)
        + 0.06 * sine(freq * 2.0, n) * np.exp(-t * 18.0)
        + knock
    )
    return sig * env


def warm_pad(midi_notes, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    attack = np.clip(t / 0.32, 0.0, 1.0)
    release = np.clip((dur_s - t) / 0.40, 0.0, 1.0)
    env = attack * release
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.56 * sine(f, n) + 0.22 * triangle(f, n, -3.5) + 0.22 * triangle(f, n, +3.5)
    return (sig / max(len(midi_notes), 1)) * env


def soft_bass(freq, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.014)) * np.exp(-t / (dur_s * 0.68))
    sig = 0.80 * sine(freq, n) + 0.20 * sine(freq * 2.0, n) * np.exp(-t * 6.5)
    return sig * env


def chime(midi_notes, dur_s=0.48):
    """Soft crystalline chime synced to TLS handshake milestones."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.32))
    sig = np.zeros(n)
    for idx, m in enumerate(midi_notes):
        f = midi_hz(m)
        sig += (
            0.72 * sine(f, n)
            + 0.20 * sine(f * 2.0, n) * np.exp(-t * 13.0)
            + 0.08 * sine(f * 3.0, n) * np.exp(-t * 22.0)
        ) * (0.90 ** idx)
    return (sig / max(len(midi_notes), 1)) * env


def lock_click_chime(midi_notes, dur_s=0.90):
    """Crisp crystalline lock-close accent with subtle metallic click."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    click = np.sin(2.0 * np.pi * 1950.0 * t) * np.exp(-t * 120.0) * 0.35
    bell = chime(midi_notes, dur_s)
    return click + bell


def soft_kick():
    n = int(0.20 * SR)
    t = np.arange(n) / SR
    f = 45.0 + 68.0 * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 12.0) * 0.78


def soft_tick(accent=False):
    n = int(0.030 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-t * (60.0 if accent else 98.0)) * (0.11 if accent else 0.065)


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# D minor / F major progression (12 bars = 24.0 s @ 120 BPM)
CHORDS = {
    "Dm":  ([57, 62, 65, 69], 38),  # A3 D4 F4 A4 | D2
    "Bb":  ([58, 62, 65, 70], 46),  # Bb3 D4 F4 Bb4 | Bb2
    "F":   ([57, 60, 65, 69], 41),  # A3 C4 F4 A4 | F2
    "C":   ([55, 60, 64, 67], 36),  # G3 C4 E4 G4 | C2
    "Gm":  ([55, 58, 62, 67], 43),  # G3 Bb3 D4 G4 | G2
    "A":   ([57, 61, 64, 69], 45),  # A3 C#4 E4 A4 | A2
}

PROG = [
    "Dm", "Bb", "F",  "C",    # bars 0-3   (0-8 s: idle, long datagram, split)
    "Gm", "Dm", "Bb", "A",    # bars 4-7   (8-16 s: fragments in flight, reassembly)
    "Dm", "Bb", "Gm", "Dm",   # bars 8-11  (16-24 s: reassembly hold, summary, reset)
]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)
    arp_pattern = [0, 2, 1, 3, 0, 2, 3, 1]

    for bar, cname in enumerate(PROG):
        bar_t = bar * 4.0 * BEAT
        notes, bass_m = CHORDS[cname]

        place(buf, bar_t, warm_pad(notes, 4.0 * BEAT + 0.16), gain=0.17, pan=0.0)
        place(buf, bar_t, soft_bass(midi_hz(bass_m), 2.0 * BEAT), gain=0.22, pan=0.0)
        place(buf, bar_t + 2.0 * BEAT, soft_bass(midi_hz(bass_m), 1.8 * BEAT), gain=0.18, pan=0.0)

        for eighth in range(8):
            m = notes[arp_pattern[eighth]]
            t_note = bar_t + eighth * 0.5 * BEAT
            pan = -0.24 if eighth % 2 == 0 else 0.24
            place(buf, t_note, soft_pluck(midi_hz(m + 12), 0.36), gain=0.10, pan=pan)

        for b in range(4):
            bt = bar_t + b * BEAT
            if b in (0, 2):
                place(buf, bt, soft_kick(), gain=0.15, pan=0.0)
            place(buf, bt + 0.5 * BEAT, soft_tick(accent=(b in (1, 3))), gain=0.42, pan=0.12)

    # Accents synced to fragmentation milestones
    cues = [
        (1.90,  [69, 74],         0.40, 0.26, -0.25),  # long IP datagram at source host
        (5.30,  [74],             0.22, 0.30, -0.10),  # split: fragment 1
        (5.42,  [77],             0.22, 0.30,  0.00),  # split: fragment 2
        (5.54,  [81],             0.26, 0.30,  0.10),  # split: fragment 3
        (9.30,  [74, 77],         0.36, 0.24, -0.20),  # fragment 1 in flight
        (10.80, [77, 81],         0.36, 0.24,  0.00),  # fragment 2 in flight
        (12.30, [81, 86],         0.36, 0.24,  0.20),  # fragment 3 in flight
        (15.10, [69, 74, 77, 81], 0.70, 0.34,  0.15),  # reassembly at destination host
        (19.60, [74, 77, 81],     0.55, 0.28,  0.00),  # summary
    ]
    for ts, mnotes, dur, g, pan in cues:
        place(buf, ts, chime(mnotes, dur), gain=g, pan=pan)

    # Smooth fade-in (0.25 s) and fade-out (0.85 s) for seamless 24.0 s loop
    fi = int(0.25 * SR)
    fo = int(0.85 * SR)
    buf[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # Gentle soft-clip & normalize to -1.5 dBFS peak
    buf = np.tanh(buf * 1.03)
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
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch4-frag-manim/frag_music.wav"
    audio = build()
    save_wav(out_path, audio)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-12)
    peak_db = 20.0 * np.log10(np.max(np.abs(audio)) + 1e-12)
    clipped = int(np.sum(np.abs(audio) >= 0.999))
    print(f"Wrote {out_path} ({DURATION:.1f}s, {SR}Hz stereo) | peak={peak_db:.2f} dBFS, rms={rms_db:.2f} dBFS, clipped={clipped}")
