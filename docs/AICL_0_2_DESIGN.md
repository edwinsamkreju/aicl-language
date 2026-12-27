# AICL 0.2: General-Purpose, AI-First Language Design

Status: staged implementation. The first AICL 0.2 increment implements expression-level if/else in the existing expression-function form. The remaining features below are proposals, not implemented features.

## Product objective

AICL targets AI code-generation and code-transformation agents first. Human readability is useful for debugging, but the primary optimization targets are:
- low and predictable model-token cost;
- a small, regular grammar with few context-sensitive rules;
- typed, canonical, language-neutral IR;
- deterministic diagnostics and reproducible builds;
- safe, local edits with stable semantic identities;
- access to the Python ecosystem without making Python syntax the source language.

AICL must not optimize source character count at the expense of model token count, correctness, debuggability, or runtime performance. All efficiency claims require controlled measurements.

## Runtime strategy

Use CPython as the first production execution target. AICL source is parsed into a typed AICL IR, checked, then lowered to Python AST. Do not translate source text into Python text and call `eval`. The compiler must construct AST nodes, validate the resulting module, and execute under an explicit runtime policy.

The reference interpreter remains a semantic oracle for the language subset it supports. Every feature must have:
1. parser and grammar tests;
2. static type-checking tests;
3. reference-interpreter tests;
4. CPython-backend equivalence tests;
5. canonical-IR and hash stability tests;
6. malformed-input and resource-limit tests.

The Python backend is not a security sandbox. Untrusted programs must run in a separate OS process/container with CPU, memory, filesystem, network, and time limits. In-process capability restrictions are not a security boundary.

## Proposed compact syntax

The proposed syntax uses explicit braces and semicolons. This avoids indentation-sensitive parsing and gives agents unambiguous block boundaries.

```aicl
aicl 0.2
f fact(n:i64)->i64 {
  var r:i64=1;
  for i in 2..=n { r*=i; }
  r
}
f abs(x:i64)->i64 = if x<0 {-x} else {x};
```

Core constructs:
- declarations: `f`, `c`, `type`, `enum`, `trait`, `impl`, `u` (import);
- bindings: immutable `let`, mutable `var`;
- blocks: `{ stmt; ...; expr }`;
- branching: `if cond { ... } else { ... }`, `match value { pattern => expr, ... }`;
- immutable local bindings: `{ let x:T = value; ...; result }`;
- loops: `for x in iterable { ... }`, `while cond { ... }`, `break`, `continue`;
- functions: positional and named arguments, defaults, variadics, closures, recursion;
- collections: `List[T]`, `Map[K,V]`, `Set[T]`, tuples, ranges, comprehensions;
- data: records, enums, tagged unions, optional values, result/error values;
- modules: explicit imports and exports;
- errors: typed `Result[T,E]` and propagation operator `?`;
- async: `async f`, `await`, tasks and streams;
- interop: declared Python module/function bindings and explicit capabilities.

The exact grammar, type rules, overload resolution, evaluation order, mutation model, and error semantics must be versioned before these constructs are enabled in the parser.

## Type-system direction

Keep inference local and deterministic. Require annotations at public function boundaries; infer local bindings and expression types. Prefer algebraic data types and parametric types over ad-hoc dynamic values. Define explicit conversions; do not silently coerce booleans to integers or integers to floats.

Initial scalar types: `i64`, `f64`, `bool`, `Str`, `Bytes`, `Unit`.
Initial constructors: `List[T]`, `Map[K,V]`, `Set[T]`, `Option[T]`, `Result[T,E]`, `Tuple[T,...]`.
Integer overflow policy: checked signed arithmetic by default. An explicit wrapping operator/library operation may be added later. Division-by-zero and invalid conversions produce structured runtime errors.

## Python interoperability

Python packages are called through explicit binding declarations. A binding records module, symbol, signature, Python/runtime version constraints, effect/capability requirements, and a manifest hash. Importing a Python module can execute arbitrary initialization code; therefore bindings are trusted-code integrations, not sandboxed plugins.

Provide:
- source-level import declarations mapped to verified binding manifests;
- positional and keyword argument mapping;
- conversion rules for supported scalar and collection types;
- explicit opaque handles for Python objects that cannot be represented in AICL;
- typed exception conversion;
- async adapter support;
- deterministic capability-denial diagnostics.

Do not claim universal Python compatibility. Document unsupported Python semantics and provide a direct escape hatch only for trusted embedding applications.

## AI-facing representation

Canonical IR remains the semantic interchange format. Extend it with:
- explicit block, control-flow, binding, call, type, effect, and exception nodes;
- stable declaration IDs and structural node IDs;
- source maps separate from semantic identity;
- typed symbol tables and module dependency summaries;
- canonical serialization and content hashes;
- schema-version migration rules.

Agent operations should support bounded symbol search, typed node inspection, diagnostics, dependency-aware edits, multi-file transactions, and check/format/test commands. Patches must include the base hash and be rejected atomically when stale or invalid.

## Implementation gates

AICL 0.2 is not feature-complete until the parser, checker, interpreter, backend, IR schema, CLI, docs, and tests agree. A feature is not complete merely because the Python backend can express it.

Release gates:
1. no known interpreter/backend semantic divergence in the conformance suite;
2. deterministic parsing, diagnostics, IR, and hashing;
3. type checks on every public function call and return boundary;
4. checked arithmetic and defined collection mutation/iteration behavior;
5. import and host-call capability model reviewed;
6. backend resource policy clearly separated from language semantics;
7. CI on supported Python versions;
8. benchmark comparison against idiomatic Python on the same task set;
9. live-agent A/B trials report provider tokens, success, correctness, retries, tool calls, latency, and cost.

## Staged implementation

1. Correct the current interpreter/type-checker semantic mismatches and add regression tests. (Initial fixes merged.)
2. Add expression-level conditional branching to AICL 0.2 across parsing, type checking, IR, interpretation, and CPython lowering. (Implemented in the first 0.2 increment.)
3. Introduce versioned block expressions and immutable `let` bindings. (Implemented for expression blocks.)
4. Add homogeneous list literals and checked list indexing. (Implemented in the next 0.2 increment; empty literals, mutation, slicing, and iteration remain staged.)
4. Add records, maps, sets, tuples, enums, and pattern matching.
5. Add imports, modules, Python bindings, and typed exception handling.
6. Add generics, closures, async/streams, and package tooling.
7. Add process isolation for untrusted execution and multi-backend conformance.
8. Run controlled live-agent experiments and optimize only where measurements show a benefit.

This is a staged language implementation, not a promise that every Python feature can be copied without trade-offs. The target is broad practical capability with a smaller, more regular semantic core.
