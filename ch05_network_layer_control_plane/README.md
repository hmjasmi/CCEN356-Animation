# Chapter 5 — Network Layer: Control Plane

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*

## Animations

| File / folder | Textbook section | Status |
|---|---|---|
| _(none yet)_ | §5.1 — Introduction | ⬜ TODO |
| [`dijkstra_link_state/`](dijkstra_link_state/) | §5.2 — Routing Algorithms (link-state / Dijkstra) | ✅ Done |
| _(none yet)_ | §5.2 — Routing Algorithms (Distance-Vector) | ⬜ TODO |
| _(none yet)_ | §5.3 — Intra-AS Routing: OSPF | ⬜ TODO |
| _(none yet)_ | §5.4 — Routing Among the ISPs: BGP | ⬜ TODO |
| _(none yet)_ | §5.5 — The SDN Control Plane | ⬜ TODO |
| _(none yet)_ | §5.6 — ICMP | ⬜ TODO |

## Completed 9:16 animation

[`dijkstra_link_state/`](dijkstra_link_state/) covers §5.2 Dijkstra
link-state routing.

- Video: [`dijkstra_link_state/routing_recreation.mp4`](dijkstra_link_state/routing_recreation.mp4)
- Scene: [`dijkstra_link_state/routing_scene.py`](dijkstra_link_state/routing_scene.py)
- Audio generator: [`dijkstra_link_state/make_audio.py`](dijkstra_link_state/make_audio.py)
- Soundtrack: [`dijkstra_link_state/routing_music.wav`](dijkstra_link_state/routing_music.wav)

## Render

Legacy shared-library scenes (when added) still run from the repo root:

```bash
manim -pql ch05_network_layer_control_plane/<script_name>.py <SceneName>
```

Import shared icons/helpers with:

```python
from shared.network_components import *
```

The completed `dijkstra_link_state/` series scene is standalone.
Reproduce it from inside that subfolder as described in the root
`README.md`.

Add a row to the table above and link the script here as each remaining
concept gets animated.
