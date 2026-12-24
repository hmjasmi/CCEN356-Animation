"""
Original royalty-free background music + synced 802.11 protocol cue chimes
for Chapter 7 Wireless & Mobile Networks animation (24.0 s, 120 BPM,
E major / C# minor, 44.1 kHz 16-bit stereo PCM, peak -1.5 dBFS).

Warm, lecture-friendly synthesis matching the CCEN 356 series feel:
warm synth pad, plucked arpeggio, soft sub-bass, subtle rhythmic ticks,
and protocol-synced chimes for DIFS, collision warning, RTS, CTS, NAV defer,
DATA delivery, and ACK confirmation.
"""

import sys
import wave
import numpy as np

SR = 44100
DURATION = 24.0
N = int(round(SR * DURATION))
BPM = 120.0
BEAT = 60.0 / BPM          # 0.50 s
PEAK_DB = -1.5

rng = np.random.default_rng(202607)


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
        0.64 * sine(freq, n)
        + 0.26 * triangle(freq, n, +2.0)
        + 0.10 * sine(freq * 2.0, n) * np.exp(-t * 10.0)
    )
    return sig * env


def warm_pad(midi_notes, dur_s):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    attack = np.clip(t / 0.30, 0.0, 1.0)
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
    env = (1.0 - np.exp(-t / 0.012)) * np.exp(-t / (dur_s * 0.65))
    sig = 0.80 * sine(freq, n) + 0.20 * sine(freq * 2.0, n) * np.exp(-t * 6.0)
    return sig * env


def chime(midi_notes, dur_s=0.45):
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.004)) * np.exp(-t / (dur_s * 0.32))
    sig = np.zeros(n)
    for idx, m in enumerate(midi_notes):
        f = midi_hz(m)
        sig += (0.76 * sine(f, n) + 0.24 * sine(f * 2.0, n) * np.exp(-t * 14.0)) * (0.9 ** idx)
    return (sig / max(len(midi_notes), 1)) * env


def soft_collision_thud(dur_s=0.38):
    """Subtle, musical low-mid alert tone for the hidden-terminal collision."""
    n = int(round(dur_s * SR))
    t = np.arange(n) / SR
    env = (1.0 - np.exp(-t / 0.005)) * np.exp(-t / 0.11)
    # Minor second / tritone gentle alert in C#m context (C#4 + D4 + G3)
    sig = (
        0.45 * sine(midi_hz(61), n)
        + 0.30 * sine(midi_hz(62), n)
        + 0.25 * triangle(midi_hz(55), n)
    )
    return sig * env


def soft_kick():
    n = int(0.20 * SR)
    t = np.arange(n) / SR
    f = 48.0 + 68.0 * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 12.0) * 0.78


def soft_tick(accent=False):
    n = int(0.030 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    noise = np.diff(noise, prepend=0.0)
    return noise * np.exp(-t * (58.0 if accent else 95.0)) * (0.11 if accent else 0.065)


def place_wrap(buf, start_s, sig, gain=1.0, pan=0.0):
    """Place signal into circular buffer so tails wrap seamlessly at 24.0 s."""
    i = int(round(start_s * SR)) % len(buf)
    lg = np.cos((pan + 1.0) * np.pi / 4.0)
    rg = np.sin((pan + 1.0) * np.pi / 4.0)
    n = len(sig)
    end = i + n
    if end <= len(buf):
        buf[i:end, 0] += gain * lg * sig
        buf[i:end, 1] += gain * rg * sig
    else:
        first = len(buf) - i
        buf[i:, 0] += gain * lg * sig[:first]
        buf[i:, 1] += gain * rg * sig[:first]
        rem = n - first
        buf[:rem, 0] += gain * lg * sig[first:]
        buf[:rem, 1] += gain * rg * sig[first:]


# E major / C# minor progression (12 bars = 24.0 s @ 120 BPM)
CHORDS = {
    "E":    ([64, 68, 71, 75], 52),   # Emaj7
    "B":    ([63, 66, 71, 75], 47),   # B
    "C#m7": ([61, 64, 68, 71], 49),   # C#m7
    "A":    ([61, 64, 69, 73], 45),   # Amaj7
    "F#m7": ([61, 64, 66, 69], 42),   # F#m7
}
PROG = [
    "E", "B", "C#m7", "A",       # bars 0-3  (0-8 s: hidden terminal & collision)
    "E", "B", "F#m7", "B",       # bars 4-7  (8-16 s: RTS, CTS, NAV defer)
    "A", "B", "C#m7", "E",       # bars 8-11 (16-24 s: DATA, ACK, clean loop)
]


def build():
    buf = np.zeros((N, 2), dtype=np.float64)
    arp_pattern = [0, 1, 2, 3, 2, 1, 3, 2]

    for bar, cname in enumerate(PROG):
        bar_t = bar * 4.0 * BEAT
        notes, bass_m = CHORDS[cname]

        place_wrap(buf, bar_t, warm_pad(notes, 4.0 * BEAT + 0.18), gain=0.17, pan=0.0)
        place_wrap(buf, bar_t, soft_bass(midi_hz(bass_m), 2.0 * BEAT), gain=0.22, pan=0.0)
        place_wrap(buf, bar_t + 2.0 * BEAT, soft_bass(midi_hz(bass_m), 1.8 * BEAT), gain=0.18, pan=0.0)

        # Gentle pulse: skip beat kicks during final loop reset bar (bar 11, 22-24 s)
        if bar < 11:
            place_wrap(buf, bar_t, soft_kick(), gain=0.16, pan=0.0)
            place_wrap(buf, bar_t + 2.0 * BEAT, soft_kick(), gain=0.13, pan=0.0)
            for b in range(4):
                place_wrap(buf, bar_t + b * BEAT + 0.5 * BEAT, soft_tick(accent=(b % 2 == 1)), gain=0.55, pan=0.12 if b % 2 else -0.12)

        # Flowing plucked arpeggio (quieter during final reset)
        arp_gain = 0.08 if bar == 11 else 0.13
        for eighth in range(8):
            m = notes[arp_pattern[eighth]]
            t_note = bar_t + eighth * 0.5 * BEAT
            pan = -0.25 if eighth % 2 == 0 else 0.25
            place_wrap(buf, t_note, soft_pluck(midi_hz(m + 12), 0.36), gain=arp_gain, pan=pan)

    # Synced 802.11 protocol cue chimes
    cues = [
        (2.0,  [76, 80],     0.15, -0.25),   # A senses DIFS & starts DATA(A)
        (4.0,  [75, 78],     0.15, +0.25),   # C senses DIFS & starts DATA(C)
        (9.8,  [76, 83],     0.16, -0.22),   # RTS(A) sent
        (12.4, [80, 83, 88], 0.18,  0.00),   # CTS(A) broadcast from AP
        (13.6, [73, 76],     0.14, +0.28),   # C locks NAV defer
        (15.6, [76, 80, 83], 0.16, -0.18),   # Collision-free DATA(A)
        (19.2, [80, 83, 88], 0.20,  0.00),   # ACK(A) delivered!
    ]
    for t_s, notes, g, pan in cues:
        place_wrap(buf, t_s, chime(notes, 0.48), gain=g, pan=pan)

    # Collision cue at t = 5.4 s
    place_wrap(buf, 5.4, soft_collision_thud(0.40), gain=0.22, pan=0.0)

    # Normalize to -1.5 dBFS
    peak = np.max(np.abs(buf))
    target = 10.0 ** (PEAK_DB / 20.0)
    if peak > 0:
        buf = buf * (target / peak)

    # Seamless micro-fade (5 ms) at boundary just in case
    fade_n = int(0.005 * SR)
    ramp = np.linspace(0.0, 1.0, fade_n)[:, None]
    buf[:fade_n] *= ramp
    buf[-fade_n:] *= ramp[::-1]

    pcm = np.clip(np.round(buf * 32767.0), -32768, 32767).astype(np.int16)
    return pcm, float(np.max(np.abs(buf)))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/workspace/ch7-wireless-manim/wireless_music.wav"
    pcm, peak_lin = build()
    with wave.open(out, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    peak_db = 20.0 * np.log10(max(peak_lin, 1e-12))
    clipped = int(np.sum(np.abs(pcm) >= 32767))
    print(f"Wrote {out}: {len(pcm)} frames ({len(pcm)/SR:.3f} s), peak={peak_db:.2f} dBFS, clipped={clipped}")


if __name__ == "__main__":
    main()
