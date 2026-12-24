"""
make_audio.py — Original royalty-free synthesized soundtrack for
CCEN 356 Chapter 1: What's a protocol? (Section 1.1.3).

Key: D major · 110 BPM · 24.0 s seamless loop (11 bars x 4 beats)
44.1 kHz 16-bit stereo PCM · peak -1.5 dBFS · zero clipping
Warm synth pad + electronic marimba / pluck arpeggio + soft bass,
soft message-send chimes synced to the 4 human/network message exchanges
(human side panned left, network side panned right), and a clean D-major
chord resolve when the protocol definition card appears.
"""
import sys
import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(DURATION * SR))
BPM = 110.0
BEAT = 60.0 / BPM          # 0.54545 s
BAR = 4.0 * BEAT           # 2.1818 s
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


def marimba(freq, dur_s):
    """Warm electronic marimba: strong fundamental + fast-decaying 4th harmonic."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / (dur_s * 0.30))
    sig = (
        0.70 * sine(freq, n)
        + 0.18 * sine(freq * 4.0, n) * np.exp(-t * 18.0)
        + 0.08 * triangle(freq, n, +3.0) * np.exp(-t * 6.0)
        + 0.04 * sine(freq * 9.2, n) * np.exp(-t * 40.0)
    )
    return sig * env


def warm_pad(midi_notes, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    attack = np.clip(t / 0.35, 0.0, 1.0)
    release = np.clip((dur_s - t) / 0.42, 0.0, 1.0)
    env = attack * release
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.56 * sine(f, n) + 0.22 * triangle(f, n, -3.0) + 0.22 * triangle(f, n, +3.0)
    return (sig / max(len(midi_notes), 1)) * env


def soft_bass(freq, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / (dur_s * 0.65))
    sig = 0.80 * sine(freq, n) + 0.20 * sine(freq * 2.0, n) * np.exp(-t * 6.5)
    return sig * env


def send_chime(midi_notes, dur_s=0.55):
    """Soft message-send chime: bell-like, gentle attack."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.006)) * np.exp(-t / (dur_s * 0.34))
    sig = np.zeros(n)
    for idx, m in enumerate(midi_notes):
        f = midi_hz(m)
        sig += (
            0.74 * sine(f, n)
            + 0.18 * sine(f * 2.0, n) * np.exp(-t * 12.0)
            + 0.08 * sine(f * 3.01, n) * np.exp(-t * 20.0)
        ) * (0.88 ** idx)
    return (sig / max(len(midi_notes), 1)) * env


def resolve_chord(midi_notes, dur_s=2.2):
    """Clean sustained D-major chord resolve for the definition card."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.05)) * np.clip((dur_s - t) / 0.9, 0.0, 1.0) * np.exp(-t / 2.4)
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.62 * sine(f, n) + 0.16 * sine(f * 2.0, n) * np.exp(-t * 2.0) + 0.06 * sine(f * 3.0, n) * np.exp(-t * 5.0)
    shimmer = 1.0 + 0.06 * np.sin(2.0 * np.pi * 4.5 * t)
    return (sig / max(len(midi_notes), 1)) * env * shimmer


def soft_kick():
    n = int(0.20 * SR)
    t = np.arange(n) / SR
    f = 46.0 + 64.0 * np.exp(-t * 28.0)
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


# D major progression, 11 bars = 24.0 s @ 110 BPM
CHORDS = {
    "D":   ([62, 66, 69, 74], 50),  # D4 F#4 A4 D5 | D3
    "A":   ([61, 64, 69, 73], 45),  # C#4 E4 A4 C#5 | A2
    "Bm":  ([62, 66, 71, 74], 47),  # D4 F#4 B4 D5 | B2
    "G":   ([62, 67, 71, 74], 43),  # D4 G4 B4 D5 | G2
    "Em":  ([59, 64, 67, 71], 40),  # B3 E4 G4 B4 | E2
    "F#m": ([61, 66, 69, 73], 42),  # C#4 F#4 A4 C#5 | F#2
}

PROG = [
    "D", "A", "Bm", "G",     # bars 0-3  (0.0-8.7 s: intro, exchanges 1-3)
    "Em", "A", "F#m", "Bm",  # bars 4-7  (8.7-17.5 s: exchange 4, definition)
    "G", "A", "D",           # bars 8-10 (17.5-24 s: practice, Q, reset)
]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)
    arp_pattern = [0, 2, 1, 3, 2, 1, 3, 2]

    for bar, cname in enumerate(PROG):
        bar_t = bar * BAR
        notes, bass_m = CHORDS[cname]

        place(buf, bar_t, warm_pad(notes, BAR + 0.16), gain=0.17, pan=0.0)
        place(buf, bar_t, soft_bass(midi_hz(bass_m), 1.9 * BEAT), gain=0.22, pan=0.0)
        place(buf, bar_t + 2.0 * BEAT, soft_bass(midi_hz(bass_m + 7), 1.6 * BEAT), gain=0.15, pan=0.0)

        for eighth in range(8):
            m = notes[arp_pattern[eighth]]
            t_note = bar_t + eighth * 0.5 * BEAT
            pan = -0.22 if eighth % 2 == 0 else 0.22
            g = 0.11 if eighth % 2 == 0 else 0.085
            place(buf, t_note, marimba(midi_hz(m + 12), 0.34), gain=g, pan=pan)

        for b in range(4):
            bt = bar_t + b * BEAT
            if b in (0, 2):
                place(buf, bt, soft_kick(), gain=0.14, pan=0.0)
            place(buf, bt + 0.5 * BEAT, soft_tick(accent=(b in (1, 3))), gain=0.40, pan=0.12)

    # Message-send chimes: scene arrows start at 2.00, 4.60, 7.20, 10.00 s (0.55 s travel)
    exchanges = [
        (2.00,  [78, 81], [81, 86]),   # Hi -> / TCP connection request ->
        (4.60,  [81, 78], [86, 81]),   # <- Hi / <- TCP connection response
        (7.20,  [78, 83], [81, 88]),   # Got the time? -> / GET ... ->
        (10.00, [83, 78], [88, 81]),   # <- 2:00 / <- <file>
    ]
    for ts, human, net in exchanges:
        place(buf, ts + 0.02, send_chime(human, 0.50), gain=0.22, pan=-0.45)
        place(buf, ts + 0.55, send_chime(net, 0.60), gain=0.24, pan=0.45)

    # Definition card appears ~12.8 s: clean D-major resolve (+ gentle reprise on Q card ~19.8 s)
    place(buf, 12.82, resolve_chord([62, 66, 69, 74, 78], 2.4), gain=0.30, pan=0.0)
    place(buf, 12.82, send_chime([86, 90], 0.9), gain=0.14, pan=0.0)
    place(buf, 19.65, resolve_chord([62, 66, 69, 74], 1.8), gain=0.16, pan=0.0)

    # Smooth fade-in (0.25 s) and fade-out (0.85 s) for seamless 24.0 s loop
    fi = int(0.25 * SR)
    fo = int(0.85 * SR)
    buf[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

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
    out_path = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch1-protocol-manim/protocol_music.wav"
    audio = build()
    save_wav(out_path, audio)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-12)
    peak_db = 20.0 * np.log10(np.max(np.abs(audio)) + 1e-12)
    clipped = int(np.sum(np.abs(audio) >= 0.999))
    print(f"Wrote {out_path} ({DURATION:.1f}s, {SR}Hz stereo) | peak={peak_db:.2f} dBFS, rms={rms_db:.2f} dBFS, clipped={clipped}")
