"""
Synthesise an original, royalty-free 120 BPM chiptune / synthwave backing track
for the ARP animation (21.0 s, 44.1 kHz, 16-bit stereo WAV).

Nothing is sampled from the original Reel audio: every voice (detuned square
lead/arp, triangle + square bass, kick, snare/clap, hi-hats) is generated here
with numpy.

Usage:  python make_audio.py [out.wav]      (default: arp_chiptune.wav)
"""

import sys
import wave

import numpy as np

SR = 44_100
BPM = 120.0
BEAT = 60.0 / BPM          # 0.5 s
STEP = BEAT / 4            # 16th note = 0.125 s
DURATION = 21.0
N = int(round(SR * DURATION))
PEAK_DB = -1.5

rng = np.random.default_rng(2026)


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_ar(n, attack, release):
    """Linear attack, exponential-ish release envelope of n samples."""
    t = np.arange(n) / SR
    dur = n / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    r = np.clip((dur - t) / max(release, 1e-4), 0, 1)
    return a * r


def square(freq, n, duty=0.5, detune_cents=0.0):
    t = np.arange(n) / SR
    f = freq * 2 ** (detune_cents / 1200)
    phase = (f * t) % 1.0
    return np.where(phase < duty, 1.0, -1.0)


def triangle(freq, n):
    t = np.arange(n) / SR
    phase = (freq * t) % 1.0
    return 4 * np.abs(phase - 0.5) - 1


def place(buf, start_s, sig, gain=1.0, pan=0.0):
    """Mix a mono signal into a stereo buffer at start_s (pan -1..1)."""
    i = int(round(start_s * SR))
    if i >= len(buf):
        return
    sig = sig[: len(buf) - i]
    lg = np.cos((pan + 1) * np.pi / 4)
    rg = np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(sig), 0] += gain * lg * sig
    buf[i:i + len(sig), 1] += gain * rg * sig


# --- drums -------------------------------------------------------------------
def kick():
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)            # pitch sweep 155 -> 45 Hz
    phase = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(phase) * np.exp(-t * 9)
    click = rng.standard_normal(n) * np.exp(-t * 400) * 0.25
    return np.tanh(1.6 * (body + click))


def snare():
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0)          # brighten
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.6
    return (noise * np.exp(-t * 18) * 0.5 + tone) * 0.9


def hat(open_=False):
    n = int((0.16 if open_ else 0.05) * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(np.diff(noise, prepend=0), prepend=0)   # high-pass
    return noise * np.exp(-t * (22 if open_ else 70)) * 0.25


# --- musical material ----------------------------------------------------------
# Chord progression (one chord per bar): Am - F - C - G, repeated; final bar Am.
CHORDS = {
    "Am": ([57, 60, 64], 45),
    "F":  ([57, 60, 65], 41),
    "C":  ([55, 60, 64], 48),
    "G":  ([55, 59, 62], 43),
}
PROG = ["Am", "F", "C", "G", "Am", "F", "C", "G", "Am", "F", "G"]   # 11 bars = 22 s > 21 s
ARP_PATTERN = [0, 1, 2, 1, 0, 1, 2, 1, 0, 1, 2, 1, 0, 1, 2, 2]      # 16th notes
BASS_PATTERN = [0, 0, 12, 0, 0, 0, 12, 0, 0, 0, 12, 0, 0, 12, 0, 12]


def build():
    buf = np.zeros((N, 2))
    steps_total = int(DURATION / STEP) + 1
    for s in range(steps_total):
        t0 = s * STEP
        if t0 >= DURATION:
            break
        bar = s // 16
        st = s % 16
        chord, root = CHORDS[PROG[min(bar, len(PROG) - 1)]]
        outro = t0 >= 19.0          # thin out the last bars' lead for a loop tail

        # drums: kick on every beat, snare on beats 2 & 4, hats on 8ths (+16ths in later bars)
        if st % 4 == 0:
            place(buf, t0, kick(), 0.85)
        if st % 8 == 4:
            place(buf, t0, snare(), 0.55)
        if st % 2 == 0 or bar >= 2:
            place(buf, t0, hat(open_=(st == 14 and bar % 2 == 1)), 0.45 if st % 2 == 0 else 0.25,
                  pan=0.25 if st % 4 else -0.2)

        # bass: driving 16th pattern, square + triangle
        bn = int(STEP * 0.85 * SR)
        bf = midi_hz(root + BASS_PATTERN[st])
        bass = 0.55 * square(bf, bn, duty=0.5) * env_ar(bn, 0.003, 0.03) + \
               0.6 * triangle(bf, bn) * env_ar(bn, 0.003, 0.03)
        place(buf, t0, bass, 0.30)

        # arpeggio: two detuned squares, alternating stereo sides
        an = int(STEP * 0.9 * SR)
        af = midi_hz(chord[ARP_PATTERN[st]] + 12)
        arp = 0.5 * square(af, an, duty=0.25, detune_cents=-7) + 0.5 * square(af, an, duty=0.5, detune_cents=+7)
        arp *= env_ar(an, 0.004, 0.04)
        place(buf, t0, arp, 0.13 if not outro else 0.10, pan=0.35 if st % 2 else -0.35)

        # lead: simple synthwave melody on 8th notes from bar 2 onward
        if bar >= 2 and st % 2 == 0 and not outro:
            melody = [76, 0, 72, 74, 76, 0, 79, 76]
            m = melody[(st // 2 + bar) % 8]
            if m:
                ln = int(STEP * 1.8 * SR)
                lf = midi_hz(m)
                lead = 0.5 * square(lf, ln, duty=0.125, detune_cents=-5) + 0.5 * square(lf, ln, duty=0.125, detune_cents=5)
                lead *= env_ar(ln, 0.01, 0.08)
                place(buf, t0, lead, 0.09, pan=0.1)

    # warm pad (soft detuned triangles) for body
    t = np.arange(N) / SR
    pad = np.zeros(N)
    for bar in range(len(PROG)):
        s0, s1 = int(bar * 16 * STEP * SR), min(int((bar + 1) * 16 * STEP * SR), N)
        if s0 >= N:
            break
        seg = np.zeros(s1 - s0)
        for m in CHORDS[PROG[bar]][0]:
            seg += triangle(midi_hz(m - 12), s1 - s0)
        seg *= env_ar(s1 - s0, 0.15, 0.15)
        pad[s0:s1] = seg
    buf[:, 0] += 0.035 * pad
    buf[:, 1] += 0.035 * pad

    # gentle saturation, fades, peak normalisation
    buf = np.tanh(buf * 1.1)
    fade_in = int(0.02 * SR)
    buf[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    fade_out = int(0.35 * SR)          # loop tail: fade the last 0.35 s
    buf[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    buf *= 10 ** (PEAK_DB / 20) / np.max(np.abs(buf))
    # Account for inter-sample (true) peaks: 4x oversampled peak estimate
    from scipy.signal import resample_poly
    for _ in range(3):
        tp = np.max(np.abs(resample_poly(buf, 4, 1, axis=0)))
        tp_db = 20 * np.log10(tp)
        if tp_db <= PEAK_DB:
            break
        buf *= 10 ** ((PEAK_DB - tp_db) / 20)
    return buf


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "arp_chiptune.wav"
    buf = build()
    pcm = (np.clip(buf, -1, 1) * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    peak = 20 * np.log10(np.max(np.abs(buf)))
    rms = 20 * np.log10(np.sqrt(np.mean(buf ** 2)))
    print(f"wrote {out}: {len(buf) / SR:.3f} s, peak {peak:.2f} dBFS, RMS {rms:.2f} dBFS")


if __name__ == "__main__":
    main()
