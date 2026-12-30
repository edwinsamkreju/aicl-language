# AI-first feature adoption for AICL

Status: research and implementation plan. This document does not claim that proposed features are implemented.

AICL should strengthen its own semantic model and AI-agent-first architecture by adopting proven compiler-engineering and agent-development practices. These proposals are designed around AICL's existing architecture.

## Adopt now: agent workflow and explicit invariants

The repository adds:

- Root `AGENTS.md` with normative engineering and verification instructions.
- `skills/aicl/SKILL.md` with an AICL-specific workflow for coding agents.

These establish a consistent repository workflow for coding agents. They are repository guidance, not language features.

## Candidate language and toolchain features

| Engineering concept | AICL direction | Existing foundation | Adoption decision |
|---|---|---|---|
| Typed effects and service dependencies | Versioned effect declarations in source and canonical IR, tied to runtime capability grants | Python binding manifests and exact per-function grants | High priority; design before source-level host calls |
| Incremental compilation/checking | Dependency graph and sound invalidation for symbol/type/IR checks | Deterministic module hashes and bounded agent inspection | High priority; first implement dependency metadata and prove invalidation |
| Property-based testing and shrinking | Deterministic generators, property assertions, replayable seeds, minimized counterexamples | pytest suite and paired benchmark harness | High priority; begin as test tooling, not new language syntax |
| Structured concurrency | Parent-scoped tasks, cancellation, deadlines, bounded task groups | Execution budgets; async is not implemented | Later; design before async/await |
| Ownership and borrowing | Explore an ownership model for a future native backend | Current CPython-oriented value semantics | Research only; avoid premature lifetime syntax |
| Compile-time derivation | Typed, deterministic code generation for records/serialization and other repetitive contracts | Records/generics are not implemented | Later, after records and generics |
| Native and WebAssembly targets | Additional backends from canonical IR with conformance tests | Reference interpreter and CPython backend | Long-term; benchmark and stabilize IR first |

## Proposed sequence

### A. Agent verification improvements

1. Add property-based tests for parser, type checker, interpreter, and patch invariants.
2. Persist failing seeds and minimized regression cases.
3. Add structured diagnostics with stable node references and expected/actual type fields.
4. Add dependency-aware context retrieval and invalidation only after dependencies are explicit and tested.

### B. Effects and capability contract

1. Specify a versioned effect vocabulary and its canonical IR representation.
2. Define how effects propagate through calls and how unknown effects are handled.
3. Bind declared effects to explicit runtime grants.
4. Reject undeclared or ungranted host operations at the appropriate static/runtime boundary.
5. Test denied access, transitive effects, stale manifests, and backend parity.

A declaration without runtime enforcement is not a security boundary. The existing in-process Python bridge remains trusted-code-only and is not a sandbox.

### C. Concurrency and native execution

1. Design task scopes, cancellation, deadlines, and resource accounting.
2. Define deterministic semantics and interpreter/backend conformance.
3. Evaluate ownership rules only where native memory management requires them.
4. Prototype a native or WebAssembly backend after the IR contract and conformance suite are mature.

## Non-goals

- Keep AICL's own language design and semantic model.
- Do not add ownership/lifetime syntax without a demonstrated need.
- Do not claim that AI-agent instructions make a language intrinsically AI-first.
- Do not add caches that can return stale semantic results.
- Do not treat declared capabilities as process isolation.
- Do not claim native performance, memory safety, or reduced agent cost before implementation and reproducible measurement.

## References

- AICL AI-first design: [AI_FIRST_DESIGN.md](AI_FIRST_DESIGN.md)
