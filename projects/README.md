# Projects

Engineering projects combine the mechanisms from several domains into one working system. Each project exists to answer a question that theory alone cannot: does the design hold when it is tested, profiled, and pushed?

Projects are built **only when their prerequisites have been studied**. This is not a checklist of things to build quickly; it is a ladder that gates each project behind the knowledge it requires.

## Project Ladder

| Project | Precondition domains | Status |
|---|---|---|
| CLI utility | 00 Foundations | Not Started |
| HTTP server from scratch | 02 Networking, 03 HTTP | Not Started |
| REST API application | 03 HTTP/API, 04 Database, 12 Testing, 08 Security basics | Not Started |
| Rate limiter | 03 HTTP/API, 06 Concurrency | Not Started |
| Worker pool | 06 Concurrency | Not Started |
| Background job processing system | 06 Concurrency, 07 Messaging | Not Started |
| URL shortener | 03 HTTP/API, 04 Database, 05 Caching | Not Started |
| Authentication service | 08 Security | Not Started |
| Notification system | 07 Messaging, 11 Reliability | Not Started |
| File processing service | 06 Concurrency, 13 Observability | Not Started |
| Payment processing simulator | 04 Database, 07 Messaging, 11 Reliability | Not Started |
| Event-driven application | 07 Messaging, 09 Architecture | Not Started |
| Key-value database | 04 Database, 01 Runtime | Not Started |
| Mini SQL engine | 04 Database, 10 Distributed Systems (later) | Not Started |
| Distributed key-value store | 10 Distributed Systems | Not Started |
| Production-like backend platform | Most domains | Not Started |

## Structure of a Project

```text
projects/<project-name>/
├── README.md          # documentation from templates/engineering-project.md
├── src/               # implementation
├── tests/             # tests
└── docs/              # architecture notes, ADRs, failure analyses
```

Each substantial project documents:

- Problem statement
- Requirements
- Architecture
- Technology choices
- Data model
- API contracts
- Security considerations
- Failure scenarios
- Testing strategy
- Performance considerations
- Observability
- Trade-offs
- Lessons learned

Use [templates/engineering-project.md](../templates/engineering-project.md) as the starting document.

## Rules

- Correctness before performance.
- Tests are part of the project, not a later task.
- Performance claims come from recorded measurements, not assumptions.
- Lessons learned are recorded honestly, including what did not work.
- A project is marked complete in this list only when its README is complete and its tests pass.
