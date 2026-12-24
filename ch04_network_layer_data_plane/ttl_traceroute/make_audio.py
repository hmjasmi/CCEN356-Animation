"""
Original royalty-free synthesized background music for the Chapter 4 / Chapter 1
"TTL & Traceroute" animation (CCEN 356 Computer Networks, Round 2 - D).

Key: E minor / G major | Tempo: 120 BPM | Duration: 24.0 s seamless loop
Sonar / ping-inspired ambient synth: soft sonar pings with echoes on each
traceroute probe, warm detuned pads, gentle pulse.
Output: /workspace/ch4-ttl-manim/ttl_music.wav (44.1 kHz, 16-bit stereo PCM)
Peak normalized to -1.50 dBFS with zero clipping.
"""

import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(DURATION * SR))
BPM = 120.0
BEAT = 60.0 / BPM
STEP = BEAT / 4.0
PEAK_DB = -1.50

rng = np.random.default_rng(4131)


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


def sonar_ping(midi, dur_s=1.1, echo=3, echo_gap=0.21):
    """Sonar-style ping: pure sine with fast attack, long decay, faint octave."""
    n = int(round((dur_s + echo * echo_gap) * SR))
    out = np.zeros(n)
    f = midi_hz(midi)
    for k in range(echo + 1):
        m = int(round(dur_s * SR))
        t = np.arange(m) / SR
        env = (1.0 - np.exp(-t / 0.003)) * np.exp(-t / (dur_s * 0.30))
        tone = (0.86 * np.sin(2 * np.pi * f * t) + 0.14 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9.0)) * env
        i = int(round(k * echo_gap * SR))
        out[i:i + m] += tone * (0.42 ** k)
    return out


def soft_pad(midi_notes, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = np.clip(t / 0.35, 0, 1) * np.clip((dur_s - t) / 0.45, 0, 1)
    sig = np.zeros(n)
    for m in midi_notes:
        f = midi_hz(m)
        sig += 0.60 * sine(f, n) + 0.20 * triangle(f, n, -6.0) + 0.20 * triangle(f, n, +6.0)
    lfo = 0.88 + 0.12 * np.sin(2 * np.pi * 0.25 * t)
    return (sig / max(len(midi_notes), 1)) * env * lfo


def sub_pulse(midi, dur_s=0.7):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    sig = 0.8 * sine(midi_hz(midi), n) + 0.2 * triangle(midi_hz(midi), n)
    return sig * (1.0 - np.exp(-t / 0.012)) * np.exp(-t / 0.32)


def soft_tick(accent=False):
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    noise = np.diff(rng.standard_normal(n), prepend=0.0)
    return noise * np.exp(-t * (60.0 if accent else 100.0)) * (0.10 if accent else 0.055)


def blip(midi, dur_s=0.18):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / 0.06)
    return sine(midi_hz(midi), n) * env


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# E minor / G major, 12 bars x 2.0 s = 24.0 s
CHORDS = {
    "Em":  ([52, 55, 59, 66], 40),
    "C":   ([52, 55, 60, 64], 36),
    "G":   ([50, 55, 59, 62], 43),
    "D":   ([50, 54, 57, 62], 38),
    "Am7": ([52, 55, 57, 60], 45),
    "Bm":  ([50, 54, 59, 62], 47),
}
PROG = [
    "Em", "C", "G", "D",        # 0-8 s   TTL decremented at each router
    "Em", "Am7", "C", "G",      # 8-16 s  traceroute i = 1, 2
    "Am7", "Bm", "C", "Em",     # 16-24 s traceroute i = 3, summary, loop reset
]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)

    for bar, name in enumerate(PROG):
        notes, root = CHORDS[name]
        t_bar = bar * 2.0
        place(buf, t_bar, soft_pad(notes, 2.10), gain=0.21)
        for b_off, g in ((0.0, 0.24), (1.0, 0.16)):
            place(buf, t_bar + b_off, sub_pulse(root), gain=g)

    steps_total = int(DURATION / STEP)
    for s in range(steps_total):
        t0 = s * STEP
        bar = min(s // 16, len(PROG) - 1)
        st = s % 16
        notes, _ = CHORDS[PROG[bar]]
        if t0 >= 22.4:
            continue
        if st % 4 == 2:
            place(buf, t0, soft_tick(accent=(st == 6)), gain=0.40, pan=0.25 if st % 8 == 2 else -0.25)
        if st % 4 == 0:
            note = notes[(st // 4 + bar) % len(notes)] + 12
            place(buf, t0, blip(note), gain=0.07, pan=-0.3 if (st // 4) % 2 == 0 else 0.3)

    # Sonar pings synced to ttl_scene.py events
    cues = [
        (0.80, 64, 0.22, -0.30),   # datagram sent, TTL 3
        (2.20, 66, 0.22, -0.10),   # router 1: TTL 3 -> 2
        (3.90, 67, 0.22,  0.10),   # router 2: TTL 2 -> 1
        (5.60, 59, 0.26,  0.30),   # router 3: TTL 1 -> 0, dropped
        (8.40, 71, 0.22,  0.00),   # traceroute begins
        (10.00, 76, 0.24, -0.35),  # i = 1 probes
        (11.60, 79, 0.22, -0.35),  # router 1 returns packets
        (13.60, 76, 0.24,  0.00),  # i = 2 probes
        (15.30, 79, 0.22,  0.00),  # router 2 returns packets
        (17.20, 76, 0.24,  0.35),  # i = 3 probes
        (19.10, 79, 0.22,  0.35),  # router 3 returns packets
        (20.60, 71, 0.20,  0.00),  # summary
    ]
    for ts, m, g, pan in cues:
        place(buf, ts, sonar_ping(m), gain=g, pan=pan)
    # reply echoes measured at the sender
    for ts, pan in ((12.3, -0.2), (16.1, 0.0), (20.0, 0.2)):
        place(buf, ts, sonar_ping(83, dur_s=0.7, echo=2), gain=0.12, pan=pan)

    fi = int(0.25 * SR)
    fo = int(0.80 * SR)
    buf[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    buf[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    buf = np.tanh(buf * 1.02)
    peak = np.max(np.abs(buf))
    if peak > 0:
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
    out_path = "/workspace/ch4-ttl-manim/ttl_music.wav"
    save_wav(out_path, audio)
    peak_db = 20.0 * np.log10(np.max(np.abs(audio)) + 1e-12)
    rms_db = 20.0 * np.log10(np.sqrt(np.mean(audio ** 2)) + 1e-12)
    clipped = int(np.sum(np.abs(audio) >= 0.999))
    print(f"Saved {out_path}: {len(audio)/SR:.3f} s, peak={peak_db:.2f} dBFS, rms={rms_db:.2f} dBFS, clipped={clipped}")
