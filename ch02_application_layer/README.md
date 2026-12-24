# Chapter 2 — Application Layer

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*

## Animations

| File / folder | Textbook section | Status |
|---|---|---|
| _(none yet)_ | §2.1 — Principles of Network Applications | ⬜ TODO |
| _(none yet)_ | §2.2 — The Web and HTTP | ⬜ TODO |
| _(none yet)_ | §2.3 — Electronic Mail (SMTP) | ⬜ TODO |
| [`dns_lookup/`](dns_lookup/) | §2.4 — DNS: The Internet's Directory Service | ✅ Done |
| _(none yet)_ | §2.5 — Peer-to-Peer Applications | ⬜ TODO |
| _(none yet)_ | §2.6 — Video Streaming and CDNs | ⬜ TODO |
| _(none yet)_ | §2.7 — Socket Programming | ⬜ TODO |

## Completed 9:16 animation

[`dns_lookup/`](dns_lookup/) covers §2.4 DNS lookup.

- Video: [`dns_lookup/dns_recreation.mp4`](dns_lookup/dns_recreation.mp4)
- Scene: [`dns_lookup/dns_scene.py`](dns_lookup/dns_scene.py)
- Audio generator: [`dns_lookup/make_audio.py`](dns_lookup/make_audio.py)
- Soundtrack: [`dns_lookup/dns_music.wav`](dns_lookup/dns_music.wav)

## Render

Legacy shared-library scenes (when added) still run from the repo root:

```bash
manim -pql ch02_application_layer/<script_name>.py <SceneName>
```

Import shared icons/helpers with:

```python
from shared.network_components import *
```

The completed `dns_lookup/` series scene is standalone. Reproduce it from
inside that subfolder as described in the root `README.md`.

Add a row to the table above and link the script here as each remaining
concept gets animated.
