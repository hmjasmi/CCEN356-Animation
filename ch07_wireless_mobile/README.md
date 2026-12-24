# Chapter 7 — Wireless and Mobile Networks

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*

## Animations

| File / folder | Textbook section | Status |
|---|---|---|
| _(none yet)_ | §7.1 — Introduction | ⬜ TODO |
| _(none yet)_ | §7.2 — Wireless Links and Network Characteristics | ⬜ TODO |
| [`wifi_80211/`](wifi_80211/) | §7.3 — WiFi: 802.11 Wireless LANs | ✅ Done |
| _(none yet)_ | §7.4 — Cellular Internet Access | ⬜ TODO |
| _(none yet)_ | §7.5 — Mobility Management | ⬜ TODO |

## Completed 9:16 animation

[`wifi_80211/`](wifi_80211/) covers §7.3 with slide-exact IEEE 802.11
terminology, including `DEFER`.

- Video: [`wifi_80211/wireless_recreation.mp4`](wifi_80211/wireless_recreation.mp4)
- Scene: [`wifi_80211/wireless_scene.py`](wifi_80211/wireless_scene.py)
- Audio generator: [`wifi_80211/make_audio.py`](wifi_80211/make_audio.py)
- Soundtrack: [`wifi_80211/wireless_music.wav`](wifi_80211/wireless_music.wav)

## Render

Legacy shared-library scenes (when added) still run from the repo root:

```bash
manim -pql ch07_wireless_mobile/<script_name>.py <SceneName>
```

Import shared icons/helpers with:

```python
from shared.network_components import *
```

The completed `wifi_80211/` series scene is standalone. Reproduce it
from inside that subfolder as described in the root `README.md`.

Add a row to the table above and link the script here as each remaining
concept gets animated.
