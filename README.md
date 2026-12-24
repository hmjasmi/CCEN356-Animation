# CCEN 356 — Computer Networks: Animation Library

Manim-based animations for **CCEN 356 (Computer Networks)** at Khalifa
University, built to accompany **Kurose & Ross, *Computer Networking: A
Top-Down Approach***.

Animations are organized **one folder per textbook chapter**, so the
repo can grow alongside the course.

## Structure

```
shared/                          reusable icon + animation library
ch01_intro/                      Ch 1 — Computer Networks and the Internet
ch02_application_layer/          Ch 2 — Application Layer
ch03_transport_layer/            Ch 3 — Transport Layer
ch04_network_layer_data_plane/   Ch 4 — Network Layer: Data Plane
ch05_network_layer_control_plane/ Ch 5 — Network Layer: Control Plane
ch06_link_layer_lans/            Ch 6 — Link Layer and LANs
ch07_wireless_mobile/            Ch 7 — Wireless and Mobile Networks
ch08_security/                   Ch 8 — Security in Computer Networks
ch09_multimedia_networking/      Ch 9 — Multimedia Networking
```

Each chapter folder has its own `README.md` listing which textbook
sections are covered, which animations exist, and which are still TODO.

## Completed 9:16 vertical animations

Sixteen standalone lecture animations are committed under `ch01_intro`
through `ch08_security`. Each topic lives in its own subfolder with a
rendered `.mp4`, a Manim scene script, `make_audio.py`, and the matching
`.wav` soundtrack.

| Chapter | Topic | Folder | Video | Scene |
|---|---|---|---|---|
| Ch 1 | Encapsulation | [`ch01_intro/encapsulation/`](ch01_intro/encapsulation/) | [`encap_recreation.mp4`](ch01_intro/encapsulation/encap_recreation.mp4) | [`encap_scene.py`](ch01_intro/encapsulation/encap_scene.py) |
| Ch 1 | Packet delays | [`ch01_intro/packet_delays/`](ch01_intro/packet_delays/) | [`delays_recreation.mp4`](ch01_intro/packet_delays/delays_recreation.mp4) | [`delays_scene.py`](ch01_intro/packet_delays/delays_scene.py) |
| Ch 1 | What is a protocol? | [`ch01_intro/whats_a_protocol/`](ch01_intro/whats_a_protocol/) | [`protocol_recreation.mp4`](ch01_intro/whats_a_protocol/protocol_recreation.mp4) | [`protocol_scene.py`](ch01_intro/whats_a_protocol/protocol_scene.py) |
| Ch 1 | Throughput / bottleneck | [`ch01_intro/throughput_bottleneck/`](ch01_intro/throughput_bottleneck/) | [`throughput_recreation.mp4`](ch01_intro/throughput_bottleneck/throughput_recreation.mp4) | [`throughput_scene.py`](ch01_intro/throughput_bottleneck/throughput_scene.py) |
| Ch 2 | DNS lookup | [`ch02_application_layer/dns_lookup/`](ch02_application_layer/dns_lookup/) | [`dns_recreation.mp4`](ch02_application_layer/dns_lookup/dns_recreation.mp4) | [`dns_scene.py`](ch02_application_layer/dns_lookup/dns_scene.py) |
| Ch 3 | TCP vs UDP | [`ch03_transport_layer/tcp_vs_udp/`](ch03_transport_layer/tcp_vs_udp/) | [`tcp_udp_recreation.mp4`](ch03_transport_layer/tcp_vs_udp/tcp_udp_recreation.mp4) | [`tcp_udp_scene.py`](ch03_transport_layer/tcp_vs_udp/tcp_udp_scene.py) |
| Ch 3 | TCP 3-way handshake | [`ch03_transport_layer/tcp_3way_handshake/`](ch03_transport_layer/tcp_3way_handshake/) | [`handshake_recreation.mp4`](ch03_transport_layer/tcp_3way_handshake/handshake_recreation.mp4) | [`handshake_scene.py`](ch03_transport_layer/tcp_3way_handshake/handshake_scene.py) |
| Ch 4 | Subnetting | [`ch04_network_layer_data_plane/subnetting/`](ch04_network_layer_data_plane/subnetting/) | [`subnet_recreation.mp4`](ch04_network_layer_data_plane/subnetting/subnet_recreation.mp4) | [`subnet_scene.py`](ch04_network_layer_data_plane/subnetting/subnet_scene.py) |
| Ch 4 | IP fragmentation | [`ch04_network_layer_data_plane/ip_fragmentation/`](ch04_network_layer_data_plane/ip_fragmentation/) | [`frag_recreation.mp4`](ch04_network_layer_data_plane/ip_fragmentation/frag_recreation.mp4) | [`frag_scene.py`](ch04_network_layer_data_plane/ip_fragmentation/frag_scene.py) |
| Ch 4 | NAT | [`ch04_network_layer_data_plane/nat/`](ch04_network_layer_data_plane/nat/) | [`nat_recreation.mp4`](ch04_network_layer_data_plane/nat/nat_recreation.mp4) | [`nat_scene.py`](ch04_network_layer_data_plane/nat/nat_scene.py) |
| Ch 4 | TTL / traceroute | [`ch04_network_layer_data_plane/ttl_traceroute/`](ch04_network_layer_data_plane/ttl_traceroute/) | [`ttl_recreation.mp4`](ch04_network_layer_data_plane/ttl_traceroute/ttl_recreation.mp4) | [`ttl_scene.py`](ch04_network_layer_data_plane/ttl_traceroute/ttl_scene.py) |
| Ch 5 | Dijkstra link-state | [`ch05_network_layer_control_plane/dijkstra_link_state/`](ch05_network_layer_control_plane/dijkstra_link_state/) | [`routing_recreation.mp4`](ch05_network_layer_control_plane/dijkstra_link_state/routing_recreation.mp4) | [`routing_scene.py`](ch05_network_layer_control_plane/dijkstra_link_state/routing_scene.py) |
| Ch 6 | ARP | [`ch06_link_layer_lans/arp/`](ch06_link_layer_lans/arp/) | [`arp_recreation.mp4`](ch06_link_layer_lans/arp/arp_recreation.mp4) | [`arp_scene.py`](ch06_link_layer_lans/arp/arp_scene.py) |
| Ch 7 | WiFi 802.11 | [`ch07_wireless_mobile/wifi_80211/`](ch07_wireless_mobile/wifi_80211/) | [`wireless_recreation.mp4`](ch07_wireless_mobile/wifi_80211/wireless_recreation.mp4) | [`wireless_scene.py`](ch07_wireless_mobile/wifi_80211/wireless_scene.py) |
| Ch 8 | Network security threats | [`ch08_security/network_security_threats/`](ch08_security/network_security_threats/) | [`threats_recreation.mp4`](ch08_security/network_security_threats/threats_recreation.mp4) | [`threats_scene.py`](ch08_security/network_security_threats/threats_scene.py) |
| Ch 8 | TLS handshake | [`ch08_security/tls_handshake/`](ch08_security/tls_handshake/) | [`tls_recreation.mp4`](ch08_security/tls_handshake/tls_recreation.mp4) | [`tls_scene.py`](ch08_security/tls_handshake/tls_scene.py) |

The earlier root-level starter scripts remain untouched as earlier
drafts/ideas (legacy style):

- [`ch01_intro/whats_a_protocol.py`](ch01_intro/whats_a_protocol.py)
- [`ch01_intro/packet_delays.py`](ch01_intro/packet_delays.py)
- [`ch01_intro/throughput_bottleneck.py`](ch01_intro/throughput_bottleneck.py)
- [`ch01_intro/encapsulation.py`](ch01_intro/encapsulation.py)
- [`ch03_transport_layer/tcp_handshake.py`](ch03_transport_layer/tcp_handshake.py)
- [`ch08_security/network_security_threats.py`](ch08_security/network_security_threats.py)
- [`ch08_security/tls_handshake.py`](ch08_security/tls_handshake.py)

Those legacy scripts import from `shared/network_components.py`. The new
series subfolders do **not**.

## Series visual and technical spec

The 16 completed animations share one lecture-ready spec:

- **Frame:** 9:16 vertical, `1080×1920`, `30 fps`
- **Video:** H.264 High@L4.1, `yuv420p`, `+faststart`
- **Audio:** AAC-LC stereo, `44.1 kHz`
- **Duration:** ~21–24 s seamless loops
- **Palette:** dark background `#070f1d`, panels `#0b1526`
- **Typography:** `Inter` + `JetBrains Mono`, drawn with Manim `Text`
  only (no LaTeX required for the new series)
- **Music:** original synthesized royalty-free background tracks
  (`make_audio.py` → `.wav`)
- **Terminology:** strictly aligned to CCEN 356 lecture slides

## Reproducing a standalone animation

Work **inside the topic subfolder**. These scenes do not import
`shared/network_components.py`.

Example for encapsulation:

```bash
cd ch01_intro/encapsulation

# 1. Synthesize the soundtrack (pass the local .wav name)
python make_audio.py encap_music.wav

# 2. Render the silent Manim scene
manim -r 1080,1920 --fps 30 --format mp4 encap_scene.py EncapsulationScene

# 3. Mux H.264 video + AAC audio
ffmpeg -y \
  -i media/videos/encap_scene/1920p30/EncapsulationScene.mp4 \
  -i encap_music.wav \
  -c:v libx264 -profile:v high -level:v 4.1 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 44100 -ac 2 \
  -movflags +faststart -shortest \
  encap_recreation.mp4
```

Use the same three steps for any other completed subfolder, substituting
that folder's scene file, scene class, and soundtrack name:

| Folder | Scene class | Soundtrack |
|---|---|---|
| `ch01_intro/encapsulation/` | `EncapsulationScene` | `encap_music.wav` |
| `ch01_intro/packet_delays/` | `DelaysScene` | `delays_music.wav` |
| `ch01_intro/whats_a_protocol/` | `ProtocolScene` | `protocol_music.wav` |
| `ch01_intro/throughput_bottleneck/` | `ThroughputScene` | `throughput_music.wav` |
| `ch02_application_layer/dns_lookup/` | `DNSLookupScene` | `dns_music.wav` |
| `ch03_transport_layer/tcp_vs_udp/` | `TcpVsUdpScene` | `tcp_udp_music.wav` |
| `ch03_transport_layer/tcp_3way_handshake/` | `TCPHandshakeScene` | `handshake_music.wav` |
| `ch04_network_layer_data_plane/subnetting/` | `SubnettingScene` | `subnet_music.wav` |
| `ch04_network_layer_data_plane/ip_fragmentation/` | `FragmentationScene` | `frag_music.wav` |
| `ch04_network_layer_data_plane/nat/` | `NATScene` | `nat_music.wav` |
| `ch04_network_layer_data_plane/ttl_traceroute/` | `TTLScene` | `ttl_music.wav` |
| `ch05_network_layer_control_plane/dijkstra_link_state/` | `DijkstraRoutingScene` | `routing_music.wav` |
| `ch06_link_layer_lans/arp/` | `ARPScene` | `arp_chiptune.wav` |
| `ch07_wireless_mobile/wifi_80211/` | `WirelessCSMACAScene` | `wireless_music.wav` |
| `ch08_security/network_security_threats/` | `ThreatsScene` | `threats_music.wav` |
| `ch08_security/tls_handshake/` | `TLSHandshakeScene` | `tls_music.wav` |

Most `make_audio.py` scripts accept the output `.wav` path as the first
argument. `subnetting/make_audio.py` and `ttl_traceroute/make_audio.py`
currently write to hardcoded paths
(`/workspace/ch4-subnet-manim/subnet_music.wav` and
`/workspace/ch4-ttl-manim/ttl_music.wav`). The committed `.wav` files in
each subfolder are the QA-verified tracks.

Manim writes the silent render under `media/videos/<scene_file>/`. If the
quality folder name differs from `1920p30`, point `ffmpeg` at the MP4
Manim actually produced.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

You'll also need [FFmpeg](https://ffmpeg.org/). A LaTeX distribution is
only required for the earlier starter scripts that typeset math; the new
9:16 series uses Manim `Text` only. See the
[Manim install guide](https://docs.manim.community/en/stable/installation.html)
for OS-specific steps. The new series also expects the `Inter` and
`JetBrains Mono` fonts to be installed.

## Rendering a legacy starter scene

```bash
manim -pql ch01_intro/whats_a_protocol.py WhatsAProtocol
```

- `-p` previews the result after rendering
- `-ql` = quick/low quality (fast, for drafting)
- `-qh` = high quality (for the final export you'd post/embed)

Every legacy chapter starter script imports from
`shared/network_components.py`, so run those commands from the **repo
root** (not from inside a chapter folder) so the import resolves.

## Component library (`shared/network_components.py`)

One shared visual language used by the earlier starter scripts:

- **Icons**: `Host`, `Server`, `Router`, `Switch`, `Firewall`, `Person`
- **Sequence-diagram helpers**: `lifeline`, `message_arrow` — for
  protocol-exchange topics drawn as a ladder diagram
- **Animation helpers**: `send_packet`, `connect`, `step_caption`
- **Color code** (consistent across all topics):

  | Color | Meaning |
  |---|---|
  | Blue (`REQUEST_COLOR`) | outbound request (SYN, GET, ...) |
  | Green (`RESPONSE_COLOR`) | response / ack |
  | Red (`ERROR_COLOR`) | error, drop, RST |
  | Orange (`RETRANSMIT_COLOR`) | retransmit / retry / timeout |
  | Purple (`SECURE_COLOR`) | encrypted / TLS traffic |

## Adding a new animation

1. Pick the textbook chapter/section the concept belongs to.
2. Storyboard the steps in plain language first (who sends what, in
   what order).
3. Write the scene in that chapter's folder. Legacy-style scripts import
   from `shared.network_components`. New 9:16 series scenes are
   standalone subfolders with their own `make_audio.py`.
4. Update that chapter's `README.md` — mark the section covered and
   link the new file.
5. Render, sanity-check, then commit.

```python
from shared.network_components import *

class ARPRequest(Scene):
    def construct(self):
        host = Host("Host A").to_edge(LEFT)
        router = Router("Gateway").to_edge(RIGHT)
        self.play(FadeIn(host), FadeIn(router))
        self.play(Create(connect(host, router)))
        self.play(*send_packet(host, router, "Who has 192.168.1.1?", color=REQUEST_COLOR))
        self.play(*send_packet(router, host, "MAC: AA:BB:...", color=RESPONSE_COLOR))
```

Most legacy topic scripts stay under ~50 lines because the icons, colors,
and packet motion are already handled by the shared library.

## License

Course material for CCEN 356, Khalifa University. Add your preferred
license in `LICENSE` (MIT is a reasonable default for teaching code).
