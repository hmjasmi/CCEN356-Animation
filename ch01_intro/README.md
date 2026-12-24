# Chapter 1 — Computer Networks and the Internet

Textbook: Kurose & Ross, *Computer Networking: A Top-Down Approach*, Ch. 1

## Completed 9:16 animations

| Folder | Textbook section | Status |
|---|---|---|
| [`whats_a_protocol/`](whats_a_protocol/) | 9th ed. §1.1.3 / 8th ed. §1.2 — What is a protocol? | ✅ Done |
| [`packet_delays/`](packet_delays/) | §1.4.1 — Four sources of packet delay | ✅ Done |
| [`throughput_bottleneck/`](throughput_bottleneck/) | §1.4 — Throughput and the bottleneck link | ✅ Done |
| [`encapsulation/`](encapsulation/) | §1.5 — Protocol Layers and Their Service Models | ✅ Done |

Each completed folder contains the rendered video, scene script, audio
generator, and soundtrack:

- [`whats_a_protocol/`](whats_a_protocol/): [`protocol_recreation.mp4`](whats_a_protocol/protocol_recreation.mp4), [`protocol_scene.py`](whats_a_protocol/protocol_scene.py), [`make_audio.py`](whats_a_protocol/make_audio.py), [`protocol_music.wav`](whats_a_protocol/protocol_music.wav)
- [`packet_delays/`](packet_delays/): [`delays_recreation.mp4`](packet_delays/delays_recreation.mp4), [`delays_scene.py`](packet_delays/delays_scene.py), [`make_audio.py`](packet_delays/make_audio.py), [`delays_music.wav`](packet_delays/delays_music.wav)
- [`throughput_bottleneck/`](throughput_bottleneck/): [`throughput_recreation.mp4`](throughput_bottleneck/throughput_recreation.mp4), [`throughput_scene.py`](throughput_bottleneck/throughput_scene.py), [`make_audio.py`](throughput_bottleneck/make_audio.py), [`throughput_music.wav`](throughput_bottleneck/throughput_music.wav)
- [`encapsulation/`](encapsulation/): [`encap_recreation.mp4`](encapsulation/encap_recreation.mp4), [`encap_scene.py`](encapsulation/encap_scene.py), [`make_audio.py`](encapsulation/make_audio.py), [`encap_music.wav`](encapsulation/encap_music.wav)

## Notes

- `whats_a_protocol/` places a human-protocol ladder next to the
  analogous network-protocol ladder and ends on the Slide 13 practice
  check.
- `packet_delays/` shows the four sources of nodal delay with fixed
  layout spacing.
- `throughput_bottleneck/` covers both `Rs < Rc` and `Rs > Rc`, draws a
  highlight box around the bottleneck link in both scenarios, and
  contrasts speed leaving the cloud.
- `encapsulation/` walks a message through the protocol stack (§1.5).
- §1.6 "Networks Under Attack" is covered by
  [`../ch08_security/network_security_threats/`](../ch08_security/network_security_threats/).

## Legacy starter scripts

These earlier root-level drafts remain untouched:

- [`whats_a_protocol.py`](whats_a_protocol.py)
- [`packet_delays.py`](packet_delays.py)
- [`throughput_bottleneck.py`](throughput_bottleneck.py)
- [`encapsulation.py`](encapsulation.py)

```bash
manim -pql ch01_intro/whats_a_protocol.py WhatsAProtocol
manim -pql ch01_intro/packet_delays.py PacketDelays
manim -pql ch01_intro/throughput_bottleneck.py Throughput
manim -pql ch01_intro/encapsulation.py Encapsulation
```

## Other §1.x topics not yet animated

- §1.1 — What is the Internet? (network of networks overview)
- §1.3 — The Network Core (circuit vs. packet switching)
- §1.6 — Networks Under Attack — see [`../ch08_security/network_security_threats/`](../ch08_security/network_security_threats/),
  which covers this at the §1.6/§8.1 "Bad guys" level (packet sniffing,
  IP spoofing, DoS)
- §1.7 — History of Computer Networking and the Internet
