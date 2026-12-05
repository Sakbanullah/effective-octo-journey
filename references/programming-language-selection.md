# Programming Language Selection for Backend Engineering

**Research date:** 2026-12-05
**Author:** Sakbanullah
**Purpose:** This document records how I chose the languages I will use across the domains in this repository. It is the reference behind every language decision in the domain READMEs and project plans.

It is a living document. The research date above is updated whenever the evidence changes, and superseded claims are rewritten rather than appended.

---

## 1. Research Methodology

This research answers one question per engineering domain: *given what I need to observe and build, which language is the right one to study it in?*

The procedure:

1. **Define the domain and its constraints.** Identify which mechanisms need to be observable (memory, threads, network I/O), whether the work is long-lived services or short-lived tooling, and what operational shape it must fit.
2. **Collect adoption evidence.** Find current measures of production usage: developer surveys, language index data, public case studies from companies that run the system in production.
3. **Collect technical evidence.** Read the official language documentation for runtime model, memory model, concurrency model, and toolchain. Where claims about performance matter, read published benchmark work and, critically, its methodology and limitations.
4. **Separate adoption from suitability.** Popularity measures how many people use a language; suitability measures how well a language's design fits the constraints of the domain. These are different questions and the document answers them separately.
5. **Check production case studies.** Where a company moved from one language to another, record why and what the result was. A migration is the strongest evidence available because it carries a real cost and a measured benefit.
6. **Record limitations.** Every claim has a scope. Benchmark numbers depend on hardware, implementation quality, and workload.

What this research is *not*: it is not a ranking of languages, and it is not a claim that the most popular language is the right choice. The document is deliberately per-domain.

### Sources used

| Source | What it measures | Role here |
|---|---|---|
| Stack Overflow Developer Survey 2025 | Self-reported use of languages and frameworks by developers | Adoption signal |
| TIOBE Index (November 2026 release) | Search-engine based language popularity index | Adoption signal, treated cautiously |
| JetBrains Developer Ecosystem 2025 | Developer tooling and language trends | Adoption signal, methodology-checked |
| GitHub Octoverse | Repository activity by language | Adoption signal, biased toward open source |
| Official language and runtime documentation | Runtime model, memory model, concurrency model, toolchain guarantees | Technical evidence |
| Published engineering case studies (Discord, Figma, Cloudflare, PostgreSQL) | Real production decisions, costs, and measured results | Best evidence available |
| Are We Fast Yet (AWFY) | Cross-language benchmark of language *implementations* | Secondary performance evidence only |
| Redis documentation | Design of an in-memory data structure server | Primary-source design reading |

Adoption sources are all methodologically different. The Stack Overflow survey is self-reported and skewed toward web developers. TIOBE measures search traffic, not actual code. Octoverse measures public repositories. None of them measures backend production usage accurately on its own. They are read together and treated as directional, not definitive.

---

## 2. Comparison Criteria

Each language is evaluated against the same criteria. The weight of each criterion changes by domain: a criterion that is decisive for a database engine is close to irrelevant for an automation script.

| Criterion | What is assessed |
|---|---|
| Industry adoption | Quantity and diversity of production use in the domain |
| Ecosystem maturity | Quality and longevity of libraries for networking, databases, testing, observability |
| Runtime and execution model | Compiled vs interpreted vs JIT; startup time; runtime overhead |
| Performance characteristics | Latency, throughput, memory footprint per unit of work |
| Memory management | Manual, GC, ownership-based; predictability, pause behavior |
| Memory safety | Whether out-of-bounds and use-after-free errors are prevented by construction |
| Concurrency and parallelism | What primitives exist; thread model; async model; whether data races are prevented |
| Security implications | Whether the language prevents classes of vulnerabilities; lifetime of the concurrency-safe default |
| Developer productivity | Speed of iteration; ergonomics; debugging experience; compile times |
| Maintainability | Readability; refactoring support; type system strength |
| Operating and deployment | Binary size; container fit; dependency footprint; observability tooling |
| Long-term sustainability | Governance; funding; community stability |

### The distinction that shapes this document

**Adoption ≠ suitability.** JavaScript is among the most used languages by any measure. That does not make it the right language to study a database storage engine in. PostgreSQL is written in C because the domain demands precise control of memory and I/O; it is not written in C because C is popular for backend work. This document tries to keep those two statements separate in every recommendation.

---

## 3. Recommendations by Engineering Domain

For each domain: primary choice, practical alternative, and the conditions under which a different language is the better answer. Justifications are given in §4.

### 3.1 General backend application development

- **Primary:** Go
- **Practical alternative:** TypeScript (Node.js), Python (FastAPI)
- **Java / Spring Boot** when the organization already carries a JVM ecosystem, or when I need the large, mature enterprise library surface.
- **Why:** Go combines a small language, a strong standard library for HTTP and networking, cheap goroutines for concurrent request handling, fast compilation, small static binaries, and a simple deployment story. It is the language I will use for general service work in this repository.
- **Adoption vs suitability:** Java and Python are more widely used overall. Go's suitability for this specific role — concurrent I/O-bound services — is higher because of its runtime design and deployment simplicity.

### 3.2 High-performance backend services

- **Primary:** Rust
- **Practical alternative:** C++ (only where an existing ecosystem requires it), Go (when the performance ceiling is modest and developer velocity matters more)
- **Why:** Rust gives C++-class performance with memory safety enforced at compile time and deterministic resource release. That combination is specifically valuable for long-running services where GC pauses or memory growth affect tail latency.
- **Adoption vs suitability:** C++ remains more widely deployed in high-performance systems, but far more of it was written before Rust existed. New systems work increasingly chooses Rust.

### 3.3 Systems programming

- **Primary:** Rust
- **Practical alternative:** C
- **Why:** Systems work lives at the level of memory layout, syscalls, and lifetime ownership. C is the lingua franca and will not be displaced for legacy and kernel-adjacent work. Rust offers the same level of control while preventing the memory-safety defects that dominate C vulnerability reports.
- **When C wins:** Kernel modules, drivers, cross-compilation targets with no Rust toolchain, and integration work with existing C codebases and ABI constraints.

### 3.4 Networking and protocol implementation

- **Primary:** Go for service-level and tooling work; Rust for library-level protocol implementations where performance is critical.
- **Practical alternative:** C (for reference implementations and interoperability with existing stacks)
- **Why:** Go's `net` and `crypto/tls` packages make it straightforward to implement and observe protocol behavior — decode handshakes, inspect DNS, build a proxy. Rust's `tokio` and `quinn` give tighter control and better performance for high-throughput implementations.
- **Adoption vs suitability:** C and C++ dominate production network stacks, but Go's simplicity makes it the superior learning environment for protocol behavior and the better choice for protocol *tools*.

### 3.5 Distributed systems

- **Primary:** Go
- **Practical alternative:** Rust
- **Why:** Distributed systems are I/O-bound and coordination-bound more than CPU-bound. Go's goroutines and channels give a natural mapping to leader loops, heartbeats, gossip, and RPC. Most modern consensus and coordination implementations (etcd, Consul's agent, Kubernetes components) are in Go, so the reading material is available in the same language.
- **When Rust wins:** When the coordination layer must live inside a larger performance-critical system, or when the memory footprint of a portable agent matters.

### 3.6 Database engineering

- **Primary (architecture study and prototyping):** Go or Rust for a from-scratch mini-SQL engine or key-value store; C for reading real database internals.
- **Practical alternative:** C++ (RocksDB, ClickHouse, most modern OLTP engines)
- **Why:** Storage engines need deterministic resource control, correct memory layout, and explicit I/O management. Go is good enough to build a working mini engine and easy enough that the language itself does not obscure the concepts. Rust gives stronger guarantees for production quality. Real database internals are read in the languages they are written in: PostgreSQL and Redis in C, InnoDB in C++, Kafka and most analytics engines in Java.
- **Important:** For learning database internals, the primary tool is reading the real implementations, not writing them. The language I implement in is chosen for comprehension.

### 3.7 Automation and scripting

- **Primary:** Shell (Bash, POSIX sh where portability matters)
- **Practical alternative:** Python, PowerShell on Windows
- **Why:** Automation at the OS level is composition of existing commands and process orchestration. Shell is the native language of that environment. Python extends that to structured data, parsing, and any logic beyond trivial branching. PowerShell is the right choice for Windows system administration.
- **Rule:** Shell for glue, Python when the logic needs data structures, parsing, or testing.

### 3.8 Security engineering and tooling

- **Primary:** Python for analysis, tooling, and scripting; Rust or Go for durable security infrastructure; C for low-level inspection
- **Practical alternative:** each of the above depending on the layer
- **Why:** Security work spans layers. Python's ecosystem (parsing, crypto bindings, protocol libraries, exploit tooling) makes it the fastest environment for analysis and automation. Rust and Go are appropriate where a security component must itself be hardened. C remains necessary for reading and writing anything that interacts with memory directly.
- **Important:** The language must be chosen by where the tool sits in the stack, not by preference.

### 3.9 Data processing

- **Primary:** Python with SQL for analysis and pipelines
- **Practical alternative:** Rust or Go for high-throughput ingestion; Java/Scala where the Hadoop/Spark ecosystem is already in place
- **Why:** Data processing is dominated by SQL and Python in practice, and the correctness of a data pipeline depends more on the data model than on the language's performance. High-throughput ingestion is a backend engineering problem, and Go or Rust are the right tools when throughput is the constraint.

### 3.10 Infrastructure and developer tooling

- **Primary:** Go
- **Practical alternative:** Shell for thin wrappers; Python for tooling that needs libraries
- **Why:** The infrastructure ecosystem (Docker, Kubernetes, Terraform, Prometheus, most CLIs) is written in Go. Learning infrastructure in the language it is written in means I can read the source when documentation is insufficient, and the deployment story (static binaries, cross-compilation) is excellent for developer tools.

### 3.11 Frontend-adjacent and full-stack work

- **Primary:** TypeScript
- **Practical alternative:** JavaScript only where a runtime constraint requires it
- **Why:** TypeScript has crossed the threshold where it is the default for new JavaScript work. The type system prevents whole classes of backend mistakes (unhandled `undefined`, wrong shapes at boundaries) and the ecosystem is mature. Not a Core backend language, but used when a project needs a UI.

---

## 4. Technical Justifications

This section explains the reasoning behind specific choices. It is deliberately about mechanisms, not preferences.

### 4.1 Why Go for general backend services

**Runtime model.** Go compiles to a static binary with no separate runtime installation. Startup is in milliseconds, which matters for containers, serverless, and CLIs. Deployment is a single file.

**Concurrency.** Goroutines are user-space threads managed by the Go runtime scheduler, multiplexed onto OS threads via M:N scheduling. A goroutine starts with a small initial stack (a few KB) that grows and shrinks, so tens or hundreds of thousands of concurrent goroutines are practical. Blocking network I/O is transparently handled by the runtime scheduler: a goroutine that blocks on I/O parks without blocking an OS thread. This makes the synchronous style of code (`read`, `write` as blocking calls) safe at scale, which is a major productivity advantage over callback- or future-based asynchronous programming.

**Memory management.** Go uses a concurrent mark-and-sweep garbage collector designed for low pause times. The pacer and concurrent marking keep stops short, but GC pauses are not eliminated, and heap growth still affects latency. This is acceptable for most request/response services and is a known limitation for latency-sensitive and memory-heavy workloads, which is exactly why some teams moved away from Go in specific services (see §4.5).

**Memory safety.** The language prevents buffer overflows in normal code, but `unsafe` and data races remain possible. The Go race detector makes data races detectable in tests, not prevented by the type system. Rust's borrow checker does the latter; this is the main technical difference between the two in the concurrency dimension.

**Toolchain.** `go fmt`, `go vet`, the race detector, built-in testing, benchmarking, and pprof profiling are part of the standard toolchain. That matters for this repository: profiling and testing are first-class without adding dependencies.

**Limitations.** The language is intentionally small: a modest, explicit feature set, errors as ordinary values rather than exceptions (which are reserved for unrecoverable panics), and no rich type system. These reduce expressive power but also reduce the abstract machinery between the programmer and the machine. In practice they help Go code stay readable across teams.

### 4.2 Why Rust for high-performance and systems work

**Memory safety without GC.** Rust enforces ownership and borrowing at compile time. A reference cannot outlive its owner, a value cannot be mutated through more than one path, and this is checked statically. The result is no garbage collector, no stop-the-world pauses, predictable deallocation, and no data races in safe code.

**Performance.** With LLVM as the backend and no runtime overhead of GC or a large runtime, Rust produces code comparable to C/C++. The key idea for long-running services is that memory is freed deterministically, so the "memory grows until GC decides to reclaim" pattern does not exist.

**The cost.** The borrow checker and lifetimes make some code harder to write. Figma's production report (§4.5) describes concrete friction: painful lifetimes, no stack traces on `Result`, buggy compression libraries, and futures ergonomics. These are real costs and should be part of the decision, not ignored.

**When not to use Rust.** Short-lived scripting, data-heavy analysis, rapid prototyping, and cases where the borrow checker fights a design that would be fine with a GC. Rust is *not* the default choice; it is the right choice when the memory-policy predictability or the performance ceiling genuinely matters.

### 4.3 Why C for reading database internals

The database engines I am most likely to study — PostgreSQL and Redis — are written in C. The reasons stated by the PostgreSQL project are performance (direct control over memory and storage layout), extensibility (the C ABI is the extension interface), and portability. Reading them requires C. That is a fact to work with, not a language ranking.

The lesson for this repository: when the goal is to understand an existing engine, use the language the engine uses. When the goal is to implement one for learning, choose a language that lets me focus on the algorithm rather than the memory management.

### 4.4 Why Java remains the choice for large event-streaming systems

Kafka is a JVM system. The JVM gives large-scale event systems a mature concurrency model, a mature ecosystem (client libraries, connectors, Schema Registry, Flink/Spark integration), and — importantly — JVM-level tuning (heap structure, GC choice) that is well understood by the operations community. For someone studying messaging and event-driven systems, understanding Kafka and its JVM characteristics is part of understanding the subject. Writing a learning implementation of a message broker in Go or Rust is fine; reading Kafka's design and operating it means working with the JVM.

### 4.5 Production evidence: when teams moved, and why

These case studies were chosen because each one documents a language *change* under real production load.

**Discord: Read States service, Go → Rust (2019, published 2020).** The service tracked read state per user per channel, with a large in-memory LRU cache. The Go garbage collector had to mark the entire LRU cache to determine reachability, and runs happened roughly every two minutes regardless of heap growth, producing latency and CPU spikes. Tuning the GOGC percentage did not fix it; shrinking the cache reduced the spikes but lowered hit rate and worsened p99. Rust frees memory on eviction immediately, so the apparent latency was lower in the smaller-cache case. After further tuning (a BTreeMap over a HashMap, better metrics, fewer copies) the Rust version beat Go on every measured performance metric. Trade-offs: nightly async ergonomics, obtuse error messages, and the cost of the rewrite.

**Figma: multiplayer server (TypeScript → Rust for the hot path).** Figma did not rewrite the whole server. One slow operation (document encoding) on a Node.js worker blocked a whole worker for all users on the documents it served. More hardware did not help because the blocking was per-worker; a process per document was too memory-heavy in a JS VM. Moving only the performance-critical path to a Rust child process removed the latency spikes and gave roughly an order-of-magnitude improvement in server-side multiplayer editing performance. Stated costs: borrow-checker friction, poor condition of some Rust libraries (they used a C library for compression), bad future ergonomics (networking stayed in Node.js).

**Cloudflare: memory-safe languages for edge infrastructure (Rust, and a documented historical C memory-safety failure).** Cloudflare explicitly attributes the Cloudbleed incident (a buffer over-read in a C module that leaked memory into responses) to C's lack of safety, and cites safety as a reason for adopting Rust in new modules.

**PostgreSQL: C as a long-term engineering decision.** The project states its implementation language choices as performance, extensibility, and portability. This is the counterweight to the migration stories: C is not legacy in a database engine; it is a deliberate choice at the level of memory control that the domain requires.

**What these case studies show together.** The evidence does not support "Rust replaces Go" or "Go replaces Java". It supports a narrower claim: *when a service's bottleneck is tied to the memory or concurrency model of its runtime, the right response is to look at the runtime, and the common answer is to move to a language with a more explicit memory policy — not necessarily to move everything, but to move the part where the policy matters.* Figma moved one hot path. Discord moved one service.

---

## 5. Adoption vs Suitability

### 5.1 What adoption data tells us

From the Stack Overflow Developer Survey 2025, the most-used languages among respondents were JavaScript (66%), HTML/CSS (61.9%), SQL (58.6%), Python (57.9%), Bash/Shell (48.7%), TypeScript (43.6%), Java (29.4%), C# (27.8%), C++ (23.5%), and PowerShell (23.2%). Among frameworks: Node.js (48.7%), React (44.7%), Express (19.9%), ASP.NET Core (19.7%), FastAPI (14.8%), and Spring Boot (14.7%).

**What this means:** JavaScript and TypeScript have enormous breadth, but the survey's respondents are not a backend-only population. The backend-relevant signals are SQL (58.6%), Python (57.9%), Java (29.4%), and the presence of FastAPI and Spring Boot as top frameworks.

From TIOBE (November 2026 release), the top languages by search index are Python, C, Java, C++, C#, JavaScript, R, SQL, Visual Basic, Go, and Rust. **What this means:** TIOBE tracks search traffic and is sensitive to AI-driven interest in Python. It confirms Go and Rust are both in the mainstream and neither is primary by this measure.

From Octoverse 2025's reporting, TypeScript, Python, and JavaScript are the dominant stories, with Rust and Go in steady ascent according to JetBrains' 2025 ecosystem analysis, which also reports PHP, Ruby, and Objective-C in long-term decline.

### 5.2 The gap, by language

| Language | Adoption | Technical suitability for backend | Where they diverge |
|---|---|---|---|
| **JavaScript / TypeScript** | Very high | Good for API services; weaker for CPU-heavy and systems work | Widest gap: used everywhere, but not the right tool for latency-sensitive or memory-constrained services |
| **Python** | Very high (high and rising) | Excellent for tooling, data, scripting; adequate for APIs (FastAPI) with a performance ceiling | Adoption is driven partly by AI/data; not evidence that Python is the best backend service language |
| **Java** | High | Excellent for large services and event platforms; JVM maturity; verbose | Suitability is high but operational weight is higher than Go for small services |
| **C# / .NET** | High | Excellent for backend; strong ecosystem (ASP.NET Core); cross-platform | More common in enterprise Windows-centric shops; less used in this repository's Linux-native context |
| **C / C++** | Very high (in systems) | Required for databases, network stacks, kernels; dangerous without discipline | Adoption in backend is concentrated in high-performance systems; not a general-service language |
| **Go** | Moderate and rising | Very high for services, networking, infrastructure, distributed systems | Better suitability than adoption suggests in backend services specifically |
| **Rust** | Moderate and rising | Very high for correctness-sensitive and high-performance work | The borrow checker raises the cost for prototyping; suits the systems end of backend |
| **Kotlin / Scala** | Moderate | High (JVM, plus better ergonomics) | Niche compared to Java, but appropriate where the JVM is required |
| **Elixir / Erlang** | Low | High for concurrent, fault-tolerant messaging | Small ecosystem; not the default for this roadmap |
| **Zig** | Low | Potentially high for systems work | Early maturity; not a default choice |

### 5.3 How this repository uses the data

Python and JavaScript are the most *adopted*, and in this roadmap they are used where their strengths actually lie: Python for analysis and tooling, TypeScript where a UI is needed. They are not used as the mental model for building services when a runtime designed for services (Go) is available. Rust is not the default either; it is used when the memory or latency model is the subject of study.

---

## 6. Limitations and Trade-offs

- **Adoption data is directional only.** Surveys are self-reported, skewed by respondent population, and measure *use*, not *production quality*. TIOBE measures search traffic. Octoverse measures public repositories. No single source is authoritative.
- **Benchmarks measure implementations, not languages.** Are We Fast Yet measures whether language *implementations* can optimize away abstraction overhead. It explicitly excludes GC and stdlib differences, and — as of this research — does not include Rust, Go, or Swift ports. It is useful for its methodology and dangerous if misread as a language ranking.
- **Production migrations are single cases.** Discord's GC problem was specific to an in-memory cache. Figma's problem was Node's single-threaded event loop. Neither is a general indictment of Go or TypeScript, and neither says Rust is required everywhere.
- **Ecosystem quality varies by domain.** Rust's library quality differs by area; Figma found custom compression libraries buggy and used a C library instead. Go's ecosystem is mature for services but thinner for numerical and ML work.
- **The language decision is a team and organizational decision.** In a real production context, the language a team can hire for, operate, and maintain matters as much as the runtime characteristics. This document cannot model that for a single-person learning repository, and does not try.
- **The roadmap will change the answers.** Some of these decisions depend on which language turns out to be productive for the author. If working in Rust consistently produces slower learning than Go, the language choice for a given topic should change, and the reason should be recorded here.

## 7. Summary Decision Table

| Domain | Primary | Alternative | Why |
|---|---|---|---|
| General backend services | Go | TypeScript/Node, Python/FastAPI | Runtime and toolchain fit for concurrent I/O-bound services |
| High-performance services | Rust | C++, Go | Memory protection and deterministic release |
| Systems programming | Rust | C | Memory safety with systems-level control |
| Networking / protocols | Go (tools), Rust (libraries) | C | Simplicity for observation, performance for throughput |
| Distributed systems | Go | Rust | Runtime matches the shape of coordination code |
| Database engineering | Go or Rust (implement), C / C++ (read) | — | Depends on the goal: implement to learn or read to understand |
| Automation | Shell, then Python | PowerShell | Native to the OS environment |
| Security tooling | Python, Rust, Go, C | — | Chosen by layer of the stack |
| Data processing | Python + SQL | Rust, Go, Java | Ecosystem and the primacy of the data model |
| Infrastructure / DevTools | Go | Shell, Python | The ecosystem speaks Go |
| UI / full-stack | TypeScript | JavaScript | Type system prevents boundary errors |

## 8. References

- Stack Overflow. *2025 Developer Survey — Technology.* <https://survey.stackoverflow.co/2025/technology> (accessed 2026-12-05).
- TIOBE. *TIOBE Index for November 2026.* <https://www.tiobe.com/tiobe-index/> (accessed 2026-12-05).
- JetBrains. *The State of Developer Ecosystem 2025 — Tools and Trends.* <https://devecosystem-2025.jetbrains.com/tools-and-trends> (accessed 2026-12-05).
- GitHub. *Octoverse 2025: TypeScript, Python, and the AI feedback loop.* <https://github.blog/news-insights/octoverse/> (accessed 2026-12-05).
- Discord. *Why Discord is switching from Go to Rust.* <https://discord.com/blog/why-discord-is-switching-from-go-to-rust> (accessed 2026-12-05).
- Figma. *Rust in Production at Figma.* <https://www.figma.com/blog/rust-in-production-at-figma/> (accessed 2026-12-05).
- Cloudflare. *A C module for Nginx in Rust.* <https://blog.cloudflare.com/rust-nginx-module/> (accessed 2026-12-05).
- PostgreSQL Global Development Group. *About PostgreSQL.* <https://www.postgresql.org/about/> (accessed 2026-12-05).
- Redis. *Redis FAQ.* <https://redis.io/docs/latest/develop/get-started/faq/> (accessed 2026-12-05).
- Smarr, S. *Are We Fast Yet.* <https://github.com/smarr/are-we-fast-yet> (accessed 2026-12-05).
- Go project. *The Go Programming Language Specification — Memory model, race detector.* <https://go.dev/ref/spec> and <https://go.dev/doc/articles/race_detector>.
- The Rust project. *The Rust Programming Language — Ownership, concurrency, async.* <https://doc.rust-lang.org/book/>.
