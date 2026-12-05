# Computer Networking

> Part of the [Backend Engineering Lab](../README.md). Phase 1 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Every backend service is a program that reads bytes off a socket, does something with them, and writes bytes back. This domain builds the understanding of what happens between the client's request and the server's handler: addressing, transport, encryption, framing, connection lifecycle, and the protocols layered on top.

**Language:** Go is used to build the protocol experiments (tracing handshakes, observing DNS, building a proxy) per [language selection](../references/programming-language-selection.md). Reference behavior is checked against `tcpdump`, `openssl s_client`, `dig`, and `curl`.

## Prerequisites

[00 Engineering Foundations](../00-engineering-foundations/README.md), especially Linux command-line fundamentals and shell scripting.

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — OSI and TCP/IP models (layers, encapsulation, why the model matters in practice)
- [ ] **Core** — IP addressing and subnetting (CIDR, routing between networks, NAT)
- [ ] **Core** — DNS (resolution path, record types, caching and TTL, failures)
- [ ] **Core** — TCP (connection lifecycle: handshake, data transfer, teardown; time-wait; retransmission)
- [ ] **Core** — TCP (flow control, congestion control, Nagle's algorithm, delayed ACKs)
- [ ] **Core** — UDP (when datagrams are the right choice)
- [ ] **Core** — TLS and certificates (handshake, TLS 1.2 vs 1.3, certificate chains, mutual TLS, common failures)
- [ ] **Core** — HTTP/1.1 (message framing, keep-alive, pipelining, chunked encoding)
- [ ] **Core** — HTTP/2 (binary framing, multiplexing, header compression, server push's fate)
- [ ] **Core** — HTTP/3 (QUIC, why HTTP/2's TCP head-of-line blocking motivated it)
- [ ] **Core** — Unix domain sockets (the local alternative to TCP, and where they outperform)
- [ ] **Deep Dive** — Connection pooling (reuse, idle timeouts, pool exhaustion)
- [ ] **Deep Dive** — Reverse proxies (forwarding semantics, `X-Forwarded-*`, hop-by-hop headers)
- [ ] **Deep Dive** — Load balancing (algorithms, health checking, connection stickiness, the LB as a failure point)
- [ ] **Deep Dive** — Network troubleshooting (`ss`, `tcpdump`, `curl -v`, `openssl`, `mtr`)
- [ ] **Deep Dive** — Network performance (bandwidth-delay product, latency floor, packet loss)
- [ ] **Core** — Network security fundamentals (what TLS does and does not protect, on-path attackers, certificate validation)
- [ ] **Optional** — Ethernet fundamentals (frames, MTU, MAC addressing)
- [ ] **Optional** — ARP (local network address resolution)

## Why This Domain Matters

Latency, timeouts, connection failures, and TLS errors are the most common "it works on my machine" problems. They cannot be diagnosed by reading application code. Traffic capture, the TCP state machine, and TLS errors are part of everyday backend diagnosis.

## When Deeper Study Becomes Worthwhile

- Congestion control: when throughput over the internet is the bottleneck rather than the service.
- HTTP/3 and QUIC: when load time matters and TCP head-of-line blocking is the measured problem.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md).

## Project Evidence

- Raccoon Coffee binds loopback, trusts `X-Forwarded-For` only behind a configured proxy, and expects Nginx. [Security review](../project-case-studies/raccoon-coffee/security-review.md) §5.
- AgroLedger's LLM transport resolves and pins DNS addresses (SSRF defence). [API/security](../project-case-studies/agroledger/api-and-security.md) §4.
