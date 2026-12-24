# Legacy v1 starter scripts

These files are superseded early drafts kept strictly for reference.
Each topic now lives in a standalone 9:16 animation subfolder:

| Archived script | Replacement |
|---|---|
| [`ch01_intro/encapsulation.py`](ch01_intro/encapsulation.py) | [`ch01_intro/encapsulation/`](../../ch01_intro/encapsulation/) |
| [`ch01_intro/packet_delays.py`](ch01_intro/packet_delays.py) | [`ch01_intro/packet_delays/`](../../ch01_intro/packet_delays/) |
| [`ch01_intro/throughput_bottleneck.py`](ch01_intro/throughput_bottleneck.py) | [`ch01_intro/throughput_bottleneck/`](../../ch01_intro/throughput_bottleneck/) |
| [`ch01_intro/whats_a_protocol.py`](ch01_intro/whats_a_protocol.py) | [`ch01_intro/whats_a_protocol/`](../../ch01_intro/whats_a_protocol/) |
| [`ch03_transport_layer/tcp_handshake.py`](ch03_transport_layer/tcp_handshake.py) | [`ch03_transport_layer/tcp_3way_handshake/`](../../ch03_transport_layer/tcp_3way_handshake/) |
| [`ch08_security/network_security_threats.py`](ch08_security/network_security_threats.py) | [`ch08_security/network_security_threats/`](../../ch08_security/network_security_threats/) |
| [`ch08_security/tls_handshake.py`](ch08_security/tls_handshake.py) | [`ch08_security/tls_handshake/`](../../ch08_security/tls_handshake/) |

The archived scripts still import [`shared/network_components.py`](shared/network_components.py)
from this directory. If you ever need to render one, run it from
`archive/legacy_v1/`:

```bash
cd archive/legacy_v1 && manim -pql ch01_intro/whats_a_protocol.py WhatsAProtocol
```
