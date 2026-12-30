# Instructions for AI agents working on AICL

These instructions apply to the entire repository. Follow the language specification, versioned IR schemas, and tests as the source of truth. If this file conflicts with those artifacts, report the conflict and follow the normative specification until it is resolved.

## Project objective

AICL is an AI-agent-oriented programming language and toolchain. Optimize for the total cost and reliability of a successful agent workflow: context retrieval, edits, validation, retries, execution, and security. Do not optimize source length in isolation.

## Required engineering loop

1. Inspect the relevant source, specification, schema, tests, and roadmap before editing.
2. Identify the canonical owner of the behavior. Fix that implementation rather than adding a parallel parser, type checker, runtime, cache, or workaround.
3. Make the smallest coherent change. Preserve existing language-version gates and compatibility behavior.
4. Add regression tests for the behavior and its failure cases.
5. If semantics or IR change, update the language specification, canonical IR schema, reference interpreter, Python backend, and parity tests as applicable.
6. Run focused tests first, then the complete test suite. Run the supported Python-version matrix when practical.
7. Report exactly what was tested and any untested paths. Do not claim performance, security, or agent-efficiency improvements without measurements.

## AICL invariants

- The typed canonical AICL-IR is the semantic interchange contract. Python implementation details must not leak into it.
- The reference interpreter is the semantic oracle. The CPython backend must preserve the same observable AICL semantics.
- Every new syntax feature must be gated by its declared language version.
- Canonical serialization and module hashes must be deterministic. Do not add nondeterministic fields to hashed IR.
- Node IDs based on paths are version-scoped. Do not claim they survive unrelated edits until durable semantic identity is implemented.
- Patches must validate their base hash, reject conflicts, type-check the complete candidate, and commit atomically.
- Effects and external access must remain explicit. Never add ambient filesystem, network, process, or arbitrary Python access to AICL programs.
- Python binding grants are not a sandbox. Do not describe the in-process Python runtime as safe for untrusted code.
- Execution budgets and collection bounds are part of the prototype's observable behavior; preserve or deliberately revise them with tests.
- Proposed syntax and roadmap items are not implemented features. Label proposals clearly.

## Testing expectations

- Parser changes: cover valid syntax, malformed syntax, precedence, and version rejection.
- Type-system changes: cover valid programs, invalid types, shadowing/name resolution, and diagnostic codes.
- Runtime changes: cover selected-branch evaluation, runtime type validation, overflow, bounds, and execution budgets where relevant.
- IR changes: update the versioned JSON Schema and test canonical output and hashing.
- Backend changes: compare results and failures against the reference interpreter.
- Agent protocol and patch changes: test malformed requests, stale hashes, conflicts, atomicity, and structured errors.
- Python interop changes: test manifest revalidation, exact grants, argument/result validation, and failure behavior.
- Prefer deterministic tests. If adding generated/property-based tests, record seeds and retain minimized regressions.

## Commands

Use the repository's declared development dependencies and CI workflow. The normal test command is:

```sh
python -m pytest
```

For CLI behavior, install the project in editable mode as documented in the README, then exercise the relevant `aicl check`, `aicl run`, or `aicl run-python` command. Do not invent CLI flags or claim a command passed unless it was actually run.

## Change discipline

- Keep documentation synchronized with implementation.
- Avoid broad refactors mixed with semantic changes.
- Do not add caches without a sound invalidation key and tests.
- Do not add a backend before defining and testing its semantic contract.
- Do not merge pull requests without explicit repository-owner approval.
