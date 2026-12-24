# Chapter 4 — Network Layer: Data Plane

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*

## Animations

| File / folder | Textbook section | Status |
|---|---|---|
| _(none yet)_ | §4.1 — Overview of the Network Layer | ⬜ TODO |
| _(none yet)_ | §4.2 — What's Inside a Router | ⬜ TODO |
| [`subnetting/`](subnetting/) | §4.3 — Subnetting (`/26`) | ✅ Done |
| [`ip_fragmentation/`](ip_fragmentation/) | §4.3 — IP fragmentation and reassembly | ✅ Done |
| [`ttl_traceroute/`](ttl_traceroute/) | §4.3 — `time to live`; Ch 1 `traceroute` | ✅ Done |
| _(none yet)_ | §4.3 — Remaining IP topics (IPv4 datagram format, IPv6) | ⬜ TODO |
| _(none yet)_ | §4.4 — Generalized Forwarding and SDN | ⬜ TODO |
| [`nat/`](nat/) | §4.5 — NAT (`NAT translation table`) | ✅ Done |
| _(none yet)_ | §4.5 — Middleboxes (firewalls) | ⬜ TODO |

## Completed 9:16 animations

- [`subnetting/`](subnetting/) covers §4.3 subnetting with a `/26` example.
  - Video: [`subnetting/subnet_recreation.mp4`](subnetting/subnet_recreation.mp4)
  - Scene: [`subnetting/subnet_scene.py`](subnetting/subnet_scene.py)
  - Audio generator: [`subnetting/make_audio.py`](subnetting/make_audio.py)
  - Soundtrack: [`subnetting/subnet_music.wav`](subnetting/subnet_music.wav)
- [`ip_fragmentation/`](ip_fragmentation/) covers §4.3 fragmentation and
  reassembly.
  - Video: [`ip_fragmentation/frag_recreation.mp4`](ip_fragmentation/frag_recreation.mp4)
  - Scene: [`ip_fragmentation/frag_scene.py`](ip_fragmentation/frag_scene.py)
  - Audio generator: [`ip_fragmentation/make_audio.py`](ip_fragmentation/make_audio.py)
  - Soundtrack: [`ip_fragmentation/frag_music.wav`](ip_fragmentation/frag_music.wav)
- [`nat/`](nat/) covers §4.5 and the `NAT translation table`.
  - Video: [`nat/nat_recreation.mp4`](nat/nat_recreation.mp4)
  - Scene: [`nat/nat_scene.py`](nat/nat_scene.py)
  - Audio generator: [`nat/make_audio.py`](nat/make_audio.py)
  - Soundtrack: [`nat/nat_music.wav`](nat/nat_music.wav)
- [`ttl_traceroute/`](ttl_traceroute/) covers §4.3 `time to live` and
  Ch 1 `traceroute`.
  - Video: [`ttl_traceroute/ttl_recreation.mp4`](ttl_traceroute/ttl_recreation.mp4)
  - Scene: [`ttl_traceroute/ttl_scene.py`](ttl_traceroute/ttl_scene.py)
  - Audio generator: [`ttl_traceroute/make_audio.py`](ttl_traceroute/make_audio.py)
  - Soundtrack: [`ttl_traceroute/ttl_music.wav`](ttl_traceroute/ttl_music.wav)

## Render

Legacy shared-library scenes (when added) still run from the repo root:

```bash
manim -pql ch04_network_layer_data_plane/<script_name>.py <SceneName>
```

Import shared icons/helpers with:

```python
from shared.network_components import *
```

The completed series scenes are standalone. Reproduce them from inside
each subfolder as described in the root `README.md`.

Add a row to the table above and link the script here as each remaining
concept gets animated.
