---
name: aicl
description: Work on the AICL programming language, compiler, canonical IR, agent protocol, Python backend, and tests. Use when editing or reviewing an AICL repository.
---

# AICL coding-agent skill

## Start with repository truth

Read the root `AGENTS.md`, then inspect only the relevant files. For a language change, inspect the grammar/parser, type checker, IR encoder/schema, both execution paths, and nearby tests. Check the current language version and roadmap before proposing syntax.

## Understand the architecture

AICL's main boundaries are:

1. AICL source and versioned grammar.
2. Parser and typed semantic analysis.
3. Canonical, deterministic, language-neutral AICL-IR.
4. Agent protocol for bounded inspection, checking, and hash-guarded patching.
5. Reference interpreter and optional CPython AST backend.
6. Explicit Python binding manifests and per-function capability grants.

Keep these boundaries intact. AICL's semantics belong to AICL, not to Python.

## Change workflow

- State the invariant being changed before editing.
- Find the canonical implementation and its regression tests.
- Implement one coherent vertical slice rather than a syntax-only stub.
- Test the positive case, negative case, and edge cases.
- Update schemas and docs whenever the public contract changes.
- Compare backend behavior with the reference interpreter.
- Inspect generated IR and hashes for deterministic output.
- Finish with a concise change summary, test commands/results, and known limitations.

## Blood-inspired engineering practices

Adopt the useful workflow ideas, not Blood's syntax or implementation:

- **Explicit invariants:** document which file owns each contract and avoid duplicate checks.
- **Small verification loops:** run the narrowest relevant tests after each change, then the full suite.
- **Property-oriented tests:** test laws and invariants across generated inputs when a deterministic generator is available; preserve failing seeds and minimized counterexamples.
- **Incremental work:** prefer dependency-aware validation and reusable analysis results, but never introduce an unsound cache or skip a check without proving invalidation.
- **Explicit effects:** model external capabilities in the language and IR before allowing source-level host calls. A declared effect must be enforced by the runtime, not merely documented.
- **Structured concurrency:** design future async/task features around parent-child lifetime, cancellation, and bounded execution. Do not add detached tasks as an implicit default.
- **Agent-readable tooling:** prefer structured diagnostics, bounded inspection, stable contracts, and machine-actionable repair information over prose-only errors.

## Safety and honesty

The CPython backend and in-process Python binding runtime are not hardened sandboxes. Do not execute untrusted code under the assumption that type checking or capability declarations alone provide isolation. Distinguish implemented behavior from proposals and benchmark evidence from hypotheses.
