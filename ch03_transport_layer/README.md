# Chapter 3 — Transport Layer

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*

## Animations

| File / folder | Textbook section | Status |
|---|---|---|
| [`tcp_vs_udp/`](tcp_vs_udp/) | §3.3 / §3.5 — UDP and TCP comparison | ✅ Done |
| [`tcp_3way_handshake/`](tcp_3way_handshake/) | §3.5 — Connection-Oriented Transport: TCP (3-way handshake) | ✅ Done |
| _(none yet)_ | §3.1–3.2 — Transport-Layer Services & Multiplexing/Demultiplexing | ⬜ TODO |
| _(none yet)_ | §3.4 — Principles of Reliable Data Transfer | ⬜ TODO |
| _(none yet)_ | §3.6 — Principles of Congestion Control | ⬜ TODO |
| _(none yet)_ | §3.7 — TCP Congestion Control | ⬜ TODO |

## Completed 9:16 animations

- [`tcp_vs_udp/`](tcp_vs_udp/) compares TCP and UDP (§3.3 / §3.5).
  - Video: [`tcp_vs_udp/tcp_udp_recreation.mp4`](tcp_vs_udp/tcp_udp_recreation.mp4)
  - Scene: [`tcp_vs_udp/tcp_udp_scene.py`](tcp_vs_udp/tcp_udp_scene.py)
  - Audio generator: [`tcp_vs_udp/make_audio.py`](tcp_vs_udp/make_audio.py)
  - Soundtrack: [`tcp_vs_udp/tcp_udp_music.wav`](tcp_vs_udp/tcp_udp_music.wav)
- [`tcp_3way_handshake/`](tcp_3way_handshake/) covers the TCP 3-way
  handshake (§3.5) with the slide-exact states `SYNSENT` / `SYN RCVD`.
  - Video: [`tcp_3way_handshake/handshake_recreation.mp4`](tcp_3way_handshake/handshake_recreation.mp4)
  - Scene: [`tcp_3way_handshake/handshake_scene.py`](tcp_3way_handshake/handshake_scene.py)
  - Audio generator: [`tcp_3way_handshake/make_audio.py`](tcp_3way_handshake/make_audio.py)
  - Soundtrack: [`tcp_3way_handshake/handshake_music.wav`](tcp_3way_handshake/handshake_music.wav)

## Render

Reproduce completed animations with the standalone 9:16 workflow in the
root [`README.md`](../README.md).

Add a row to the table above and link the script here as each remaining
concept gets animated.
