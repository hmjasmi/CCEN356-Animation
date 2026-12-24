# Chapter 8 — Security in Computer Networks

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*

## Animations

| File / folder | Textbook section | Status |
|---|---|---|
| [`network_security_threats/`](network_security_threats/) | §8.1 / Ch 1 §1.6 — What Is Network Security? ("Bad guys": packet sniffing, IP spoofing, DoS) | ✅ Done |
| [`tls_handshake/`](tls_handshake/) | §8.6 — Securing TCP Connections: TLS | ✅ Done |
| _(none yet)_ | §8.2 — Principles of Cryptography | ⬜ TODO |
| _(none yet)_ | §8.3 — Message Integrity and Digital Signatures | ⬜ TODO |
| _(none yet)_ | §8.4 — End-Point Authentication | ⬜ TODO |
| _(none yet)_ | §8.5 — Securing Email | ⬜ TODO |
| _(none yet)_ | §8.7 — Network-Layer Security: IPsec, VPNs | ⬜ TODO |
| _(none yet)_ | §8.8 — Securing Wireless LANs | ⬜ TODO |
| _(none yet)_ | §8.9 — Firewalls and Intrusion Detection | ⬜ TODO |

## Completed 9:16 animations

- [`network_security_threats/`](network_security_threats/) covers §8.1
  and Ch 1 §1.6 "Bad guys": packet sniffing, IP spoofing, and DoS.
  - Video: [`network_security_threats/threats_recreation.mp4`](network_security_threats/threats_recreation.mp4)
  - Scene: [`network_security_threats/threats_scene.py`](network_security_threats/threats_scene.py)
  - Audio generator: [`network_security_threats/make_audio.py`](network_security_threats/make_audio.py)
  - Soundtrack: [`network_security_threats/threats_music.wav`](network_security_threats/threats_music.wav)
- [`tls_handshake/`](tls_handshake/) covers §8.6 TLS handshake.
  - Video: [`tls_handshake/tls_recreation.mp4`](tls_handshake/tls_recreation.mp4)
  - Scene: [`tls_handshake/tls_scene.py`](tls_handshake/tls_scene.py)
  - Audio generator: [`tls_handshake/make_audio.py`](tls_handshake/make_audio.py)
  - Soundtrack: [`tls_handshake/tls_music.wav`](tls_handshake/tls_music.wav)

## Legacy starter scripts

These earlier root-level drafts remain untouched:

- [`network_security_threats.py`](network_security_threats.py)
- [`tls_handshake.py`](tls_handshake.py)

```bash
manim -pql ch08_security/network_security_threats.py NetworkSecurity
manim -pql ch08_security/tls_handshake.py TLSHandshake
```

Import shared icons/helpers with:

```python
from shared.network_components import *
```

The completed series scenes are standalone. Reproduce them from inside
each subfolder as described in the root `README.md`.

Add a row to the table above and link the script here as each remaining
concept gets animated.
