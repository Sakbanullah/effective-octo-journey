# Messaging and Event-Driven Systems

> Part of the [Backend Engineering Lab](../README.md). Phase 3 in the [roadmap](../ROADMAP.md). **Status: Not Started.**

## Purpose

Backend systems increasingly communicate by messages and events rather than synchronous calls. This domain covers queues, brokers, delivery guarantees, retries, ordering, consumers, and the patterns that make event-driven systems correct (outbox, idempotent consumers, deduplication).

**Language:** Kafka and RabbitMQ are studied as production systems in Java/JVM ecosystems; message-producing and consuming code is written in Go per [language selection](../references/programming-language-selection.md).

## Prerequisites

[06 Concurrency and Parallelism](../06-concurrency-and-parallelism/README.md). [04 Database Engineering](../04-database-engineering/README.md) for the transactional outbox. [11 Reliability Engineering](../11-reliability-engineering/README.md) for retry semantics.

## Priority Classification

Definitions are in [README §6](../README.md#6-learning-priorities-and-depth).

## Topics

- [ ] **Core** — Message queues (decoupling producer from consumer, bounded buffers, backpressure)
- [ ] **Core** — Publish/subscribe (topics, fan-out, subscriber independence)
- [ ] **Core** — Delivery guarantees (at-most-once, at-least-once, exactly-once; what is actually achievable)
- [ ] **Core** — Retries and exponential backoff (retry policy, jitter, poison messages)
- [ ] **Core** — Dead-letter queues (parking messages that cannot be processed, and alerting on them)
- [ ] **Core** — Idempotent consumers (processing the same message twice without changing state twice)
- [ ] **Core** — Message deduplication (deduplication keys, deduplication windows)
- [ ] **Core** — Backpressure (consumer lag, bounded prefetch, pausing consumption)
- [ ] **Core** — Message ordering (per-key ordering, partition ordering, where ordering is guaranteed)
- [ ] **Core** — Consumer groups (partition assignment, rebalancing, offsets)
- [ ] **Deep Dive** — Transactional outbox (writing the event in the same transaction as the state change)
- [ ] **Deep Dive** — Event sourcing (events as the source of truth, replay, projections)
- [ ] **Deep Dive** — Event-driven architecture (choreography vs orchestration, event contracts, schema evolution)
- [ ] **Deep Dive** — Kafka (partitions, replication, ISR, log compaction, consumer offset commit, Kafka internals)
- [ ] **Deep Dive** — RabbitMQ (exchanges, routing keys, acknowledgements, prefetch, quorum queues)

## Why This Domain Matters

Event-driven systems trade one set of failures (timeouts) for another (duplicates, ordering violations, lost events). The patterns in this domain exist specifically to handle those new failure modes, and are frequently skipped by teams that adopt a broker without adopting the patterns.

## When Deeper Study Becomes Worthwhile

- Outbox: as soon as a service changes state and emits an event.
- Event sourcing: when audit history and replay are genuine requirements.
- Exactly-once: only after understanding why it cannot be assumed across systems.

## Documenting a Topic

Follow [templates/learning-topic.md](../templates/learning-topic.md).

## Project Evidence

- No project emits events or uses a broker. TryoutSim's `Notification` table is the closest structure and is a natural target for an outbox experiment. [Gaps §C](../project-case-studies/ENGINEERING-KNOWLEDGE-GAPS.md).
