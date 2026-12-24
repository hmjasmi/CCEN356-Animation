# Chapter 6 — Link Layer and LANs

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*

## Animations

| File / folder | Textbook section | Status |
|---|---|---|
| _(none yet)_ | §6.1 — Introduction to the Link Layer | ⬜ TODO |
| _(none yet)_ | §6.2 — Error-Detection and -Correction Techniques | ⬜ TODO |
| _(none yet)_ | §6.3 — Multiple Access Links and Protocols | ⬜ TODO |
| [`arp/`](arp/) | §6.4 — ARP (`ARP QUERY` / `ARP RESPONSE` / `ARP table`) | ✅ Done |
| _(none yet)_ | §6.4 — LANs and link-layer addressing | ⬜ TODO |
| _(none yet)_ | §6.5 — Ethernet | ⬜ TODO |
| _(none yet)_ | §6.6 — Link-Layer Switches | ⬜ TODO |

## Completed 9:16 animation

[`arp/`](arp/) covers §6.4 ARP, including `ARP QUERY`, `ARP RESPONSE`,
the `ARP table`, and the `20 min` TTL.

- Video: [`arp/arp_recreation.mp4`](arp/arp_recreation.mp4)
- Scene: [`arp/arp_scene.py`](arp/arp_scene.py)
- Audio generator: [`arp/make_audio.py`](arp/make_audio.py)
- Soundtrack: [`arp/arp_chiptune.wav`](arp/arp_chiptune.wav)

## Render

Legacy shared-library scenes (when added) still run from the repo root:

```bash
manim -pql ch06_link_layer_lans/<script_name>.py <SceneName>
```

Import shared icons/helpers with:

```python
from shared.network_components import *
```

The completed `arp/` series scene is standalone. Reproduce it from
inside that subfolder as described in the root `README.md`.

Add a row to the table above and link the script here as each remaining
concept gets animated.
