# 0007. Expression language: CEL

- **Status:** Accepted
- **Date:** 2026-12-10
- **Related:** T-002, core-model §4.6 and §6, [0006](0006-authorization.md)

## Context

Product rules (expression overrides and extra conditions) and permission conditions need a safe, typed expression language. It has to be authored in a visual builder or as raw text, and evaluated identically in several languages.

## Decision

- **Language:** **Common Expression Language (CEL).**
- **Where it's evaluated:**
  - `calc-engine-cpp` is the **only** place product rules are evaluated, using `cel-cpp`.
  - `authz-go` evaluates permission conditions with `cel-go`.
  - `catalog-flask` uses a Python CEL library **only to validate** expressions when they're saved (syntax and type checking against the declared variables). It never decides a rule.
- **Variables and functions** are declared in one shared definition in `contracts/`, for example `employee`, `dependent`, `selection`, `plan`, `product`, `subject`, `resource` and `now()`. Every implementation loads the same definitions.
- **Custom functions** (for example `product(id)` or `selection.count(...)`) are specified once and implemented in each runtime that needs them.
- **Conformance tests:** a shared set of expressions with their expected results runs in CI against every CEL runtime we use.
- **Limits:** a maximum expression length and cost limit are enforced. Expressions are compiled when saved and cached.
- **Authoring:** a visual builder produces CEL, and advanced users can edit the raw text. The builder's model is stored next to the expression so the visual editor can show it again.

## Consequences

- Several runtimes means the conformance suite is essential.
- CEL isn't Turing-complete, so rules can't loop or run away.

## Alternatives considered

| Option | Why not |
|---|---|
| JSONLogic | Easy to build visually, but hard to read as text, and has a weaker type system. |
| Our own language | We'd have to maintain parsers and evaluators in several languages. |
