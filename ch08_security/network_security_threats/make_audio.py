"""
make_audio.py — Original royalty-free synthesized soundtrack for
CCEN 356 · Ch 1 §1.6 / Ch 8 §8.1 "Bad guys" — Network Security Threats.

Key: E minor · 120 BPM · 24.0 s seamless loop · 44.1 kHz 16-bit stereo PCM
Tense, crisp cyber-synth: pulsing eighth-note bass, 16th-note arp, minor pad.
SFX cues: sniff/record chime, spoof warning ping, DoS flood percussion ramp.
"""
import sys
import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(DURATION * SR))
BPM = 120.0
BEAT = 60.0 / BPM
PEAK_DB = -1.5
rng = np.random.default_rng(20261224)


def midi_hz(m):
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def t_arr(n):
    return np.arange(n) / SR


def sine(f, n):
    return np.sin(2.0 * np.pi * f * t_arr(n))


def saw(f, n):
    return 2.0 * ((f * t_arr(n)) % 1.0) - 1.0


def square(f, n):
    return np.sign(np.sin(2.0 * np.pi * f * t_arr(n)))


def pulse_bass(m, dur_s):
    n = int(round(dur_s * SR))
    t = t_arr(n)
    f = midi_hz(m)
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.45))
    sig = 0.55 * sine(f, n) + 0.30 * saw(f, n) * np.exp(-t * 9.0) + 0.15 * square(f * 0.5, n) * 0.5
    return sig * env


def arp_note(m, dur_s=0.16):
    n = int(round(dur_s * SR))
    t = t_arr(n)
    f = midi_hz(m)
    env = (1.0 - np.exp(-t / 0.002)) * np.exp(-t / 0.055)
    return (0.6 * square(f, n) * 0.5 + 0.4 * saw(f, n)) * env


def pad(notes, dur_s):
    n = int(round(dur_s * SR))
    t = t_arr(n)
    env = np.clip(t / 0.25, 0, 1) * np.clip((dur_s - t) / 0.30, 0, 1)
    sig = np.zeros(n)
    for m in notes:
        f = midi_hz(m)
        sig += 0.5 * saw(f, n) * 0.35 + 0.5 * sine(f * 1.003, n)
    # simple one-pole low-pass for a darker, tense pad
    out = np.zeros(n)
    a = 0.12
    acc = 0.0
    for i in range(n):
        acc += a * (sig[i] - acc)
        out[i] = acc
    return out / len(notes) * env


def kick(hard=1.0):
    n = int(0.22 * SR)
    t = t_arr(n)
    f = 42.0 + 90.0 * np.exp(-t * 30.0)
    ph = 2.0 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 11.0) * 0.85 * hard


def hat(accent=False):
    n = int(0.035 * SR)
    t = t_arr(n)
    nz = np.diff(rng.standard_normal(n), prepend=0.0)
    return nz * np.exp(-t * (70.0 if accent else 110.0)) * (0.10 if accent else 0.06)


def snare(g=1.0):
    n = int(0.12 * SR)
    t = t_arr(n)
    nz = rng.standard_normal(n)
    body = sine(190.0, n) * np.exp(-t * 30.0) * 0.4
    return (nz * np.exp(-t * 28.0) * 0.35 + body) * g


def record_chime():
    """Two-note rising digital chime: C records the packet passing by."""
    parts = []
    for k, m in enumerate([76, 83]):
        n = int(0.42 * SR)
        t = t_arr(n)
        f = midi_hz(m)
        s = (sine(f, n) + 0.25 * sine(2 * f, n) * np.exp(-t * 10)) * np.exp(-t / 0.11)
        parts.append((k * 0.11, s))
    n = int(0.56 * SR)
    out = np.zeros(n)
    for off, s in parts:
        i = int(off * SR)
        out[i:i + len(s)] += s[: n - i]
    return out


def warning_ping():
    """Dissonant two-tone warning ping for the false source address."""
    n = int(0.55 * SR)
    t = t_arr(n)
    trem = 0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 14.0 * t))
    s = (sine(midi_hz(82), n) + 0.8 * sine(midi_hz(83), n)) * np.exp(-t / 0.16) * trem
    return s * 0.6


def flood_hit(g=1.0):
    n = int(0.07 * SR)
    t = t_arr(n)
    nz = np.diff(rng.standard_normal(n), prepend=0.0)
    tone = sine(1200.0, n) * 0.3
    return (nz * 0.25 + tone) * np.exp(-t * 55.0) * g


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# E minor progression, 12 bars x 2.0 s = 24.0 s
CHORDS = {
    "Em":  ([52, 55, 59, 64], 40),
    "C":   ([52, 55, 60, 64], 36),
    "Am":  ([52, 57, 60, 64], 33),
    "B":   ([51, 54, 59, 63], 35),
    "F#m": ([54, 57, 61, 66], 42),
}
PROG = ["Em", "Em", "C", "B",      # 0-8 s   intro + packet sniffing
        "Am", "Am", "C", "B",      # 8-16 s  IP spoofing
        "Em", "F#m", "C", "B"]     # 16-24 s DoS + loop reset

# timeline landmarks (scene seconds)
ACT1, ACT2, ACT3 = 1.30, 7.70, 14.40


def build():
    buf = np.zeros((N, 2))
    arp_pat = [0, 2, 1, 3, 2, 0, 3, 1, 0, 2, 3, 1, 2, 3, 1, 2]
    for bar, name in enumerate(PROG):
        bt0 = bar * 4 * BEAT
        notes, bass = CHORDS[name]
        place(buf, bt0, pad(notes, 4 * BEAT + 0.1), gain=0.16)
        tense = bt0 >= ACT3 - 0.01
        for e in range(8):
            tt = bt0 + e * 0.5 * BEAT
            if tt >= 22.6:
                continue
            m = bass + (12 if e % 4 == 3 else 0)
            place(buf, tt, pulse_bass(m, 0.24), gain=0.30 if e % 2 == 0 else 0.22)
        for s16 in range(16):
            tt = bt0 + s16 * 0.25 * BEAT
            if tt < 0.9 or tt >= 22.6:
                continue
            m = notes[arp_pat[s16]] + 12
            place(buf, tt, arp_note(m), gain=0.075 if not tense else 0.095,
                  pan=-0.3 if s16 % 2 == 0 else 0.3)
        for b in range(4):
            tt = bt0 + b * BEAT
            if tt >= 22.6:
                continue
            place(buf, tt, kick(1.0 if b in (0, 2) else 0.8), gain=0.30 if tense else 0.24)
            place(buf, tt + 0.5 * BEAT, hat(accent=(b % 2 == 1)), gain=0.5, pan=0.15)
            if tense and b in (1, 3):
                place(buf, tt, snare(0.8), gain=0.28, pan=-0.1)

    # --- SFX ---
    # Act 1: packet leaves B (~2.9 s) soft tick; C reads/records (~4.3-5.0 s): record chime
    place(buf, 4.45, record_chime(), gain=0.30, pan=0.25)
    place(buf, 5.05, record_chime() * 0.6, gain=0.22, pan=-0.25)   # recorded copy stored
    # Act 2: C injects packet (~8.9 s) low tick; false source highlighted (~9.7 s): warning ping
    place(buf, 8.95, kick(0.7), gain=0.20)
    place(buf, 9.75, warning_ping(), gain=0.34, pan=0.2)
    place(buf, 11.9, warning_ping() * 0.7, gain=0.22, pan=-0.3)    # forged packet reaches A
    # Act 3: select target ring (~15.4), break into hosts (~16.4), flood waves, overwhelm, legit blocked
    place(buf, 15.45, kick(1.0), gain=0.26)
    place(buf, 16.45, warning_ping() * 0.6, gain=0.20)
    t0 = 18.25
    k = 0
    while t0 < 20.05:
        frac = (t0 - 18.25) / 1.8
        place(buf, t0, flood_hit(0.6 + 0.6 * frac), gain=0.16 + 0.12 * frac, pan=(-0.5 + (k % 5) * 0.25))
        t0 += 0.125 - 0.045 * frac
        k += 1
    place(buf, 20.10, kick(1.3), gain=0.34)                          # target overwhelmed
    place(buf, 20.12, snare(1.0), gain=0.22)
    place(buf, 21.35, warning_ping() * 0.8, gain=0.26, pan=-0.35)    # legitimate traffic blocked

    fi = int(0.20 * SR)
    fo = int(0.90 * SR)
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
    out = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch8-threats-manim/threats_music.wav"
    a = build()
    save_wav(out, a)
    print(f"Wrote {out} | peak={20*np.log10(np.max(np.abs(a))):.2f} dBFS rms={20*np.log10(np.sqrt(np.mean(a**2))):.2f} dBFS clipped={int(np.sum(np.abs(a)>=0.999))}")
