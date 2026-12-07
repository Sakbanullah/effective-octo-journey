# <Topic Title>

> Domain: [<NN Domain>](../<NN-domain>/README.md) · **Status:** Not Started · **Started:** — · **Last updated:** —

Copy this file into the relevant domain directory as `<topic-slug>.md` and replace the placeholders. Delete sections that genuinely do not apply and say why; do not leave them empty.

## Objective

What I want to be able to explain, implement, or diagnose after studying this topic. One short paragraph, stated so that it can be checked later.

## Prerequisites

Topics that must be understood first, with links. If a prerequisite is not yet met, this topic waits.

## Learning Priority

**Core** / **Deep Dive** / **Advanced Exploration** / **Optional** — and one sentence on why this topic holds that priority (see [README §6](../../README.md#6-learning-priorities-and-depth)).

## Core Theory

The concept, explained in my own words. Definitions, the problem it solves, and where it fits in a backend system.

## Internal Mechanisms

How it actually works underneath. This is the section that separates "I can use the library" from "I can reason about the behavior". Include diagrams where a flow or state machine is clearer than prose.

## Practical Applications

Where this appears in real backend systems. Concrete examples, and the cases where it is the wrong choice.

## Implementation

The code I wrote to confirm understanding. Link the source, explain the design, and note what is deliberately simplified.

## Experiments

Measurements or investigations that involved this topic. Link the experiment records.

## Testing

How I verified the understanding: tests written, cases covered, and what those tests do *not* prove.

## Complexity Analysis

Where relevant: time and space complexity of the key operations, and the conditions that change the answer.

## Performance Analysis

Where relevant: measured cost of the operations, with a reference to the recorded environment and method. No numbers without a source.

## Rabbit Holes

Deeper questions that emerged while studying the topic. These are leads to follow, not required reading. A good rabbit hole is a specific question that, if answered, would change how I design something.

Example (PostgreSQL indexing):

- How are B-tree pages structured and what triggers a page split?
- How does MVCC change what an index-only scan can do?
- When does the planner choose a sequential scan, and how is that estimated?
- What is index bloat and how does `VACUUM` interact with it?
- What is the write cost of each extra index?

Only list rabbit holes that genuinely came up.

## Findings

What I now understand that I did not before. The summary I would give a colleague.

## Limitations

What this topic page does not cover, what I have not verified, and where my implementation differs from a production system.

## Trade-offs

The engineering decisions this topic implies: when to use the mechanism, when not to, and what is given up in each case.

## References

- Official documentation (URL, section, accessed date).
- Specifications or standards (with version).
- Books, papers, talks (with how they were consulted).
- Engineering case studies or blog posts (with a note on what they establish and their limits).
