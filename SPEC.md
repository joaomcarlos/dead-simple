# DEAD Simple specification

**Version:** 0.1.0

**Status:** Draft

DEAD Simple (DS) is a language- and framework-agnostic pattern for organizing a software project by capability. This document defines the normative core. Examples and framework profiles demonstrate the core without extending it.

The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** describe requirement strength.

## 1. Vocabulary

### Capability

A behavior the system owns and that can be named in product or domain language, such as `contracts`, `payments`, `users_api`, or `ticketing`.

### Module

A directory that owns one capability and presents it as a black box. A module is either:

- a **leaf module**, which implements a capability; or
- an **organization module**, which groups closely related child modules.

“Module” describes ownership in this specification. A language may also require package markers, manifests, namespaces, or exports.

### Boundary adapter

Code that connects an external delivery mechanism to a capability. Examples include HTTP handlers, message subscribers, CLI commands, scheduled jobs, and GUI event handlers.

### Composition point

The place where boundary adapters are registered with an application or with a parent module. For an API this is commonly `app/routing`; for an event application it may register subscribers and publishers.

### Contract

An explicit description of data accepted or exposed by a capability. A contract may be a type, schema, class, interface, record, or equivalent construct in the host ecosystem.

## 2. The module invariant

Every leaf module MUST make four responsibilities identifiable:

| Responsibility | Required name | Purpose |
| --- | --- | --- |
| Accepted data | `input` | Contracts entering the capability. |
| Exposed data | `output` | Contracts deliberately returned or emitted by the capability. |
| Behavior | `logic` | Decisions, state transitions, and capability orchestration. |
| Owned failures | `errors` | Failure types and failure vocabulary belonging to the capability. |

Each responsibility MAY be a single file or a same-named directory. The language's normal file extension and naming style apply.

```text
capability/
├── input.<ext> | input/
├── output.<ext> | output/
├── logic.<ext> | logic/
└── errors.<ext> | errors/
```

A role MUST NOT be omitted merely because it currently carries no data. It MUST have an explicit native representation: for example a `NoInput` type, an empty schema, a same-named namespace with a short explanation, or an equivalent marker. A framework profile MAY define that representation, but it MUST NOT make the role implicit. An operation such as a read with no request body can reuse the module's explicit no-input representation instead of inventing a transport-specific payload.

## 3. Capability ownership

1. A business capability MUST live in one named module.
2. Its input contracts, output contracts, behavior, and owned errors MUST live inside that module.
3. Code outside the module MUST use its explicit public boundary and MUST NOT import replaceable implementation details.
4. A module SHOULD be named in domain or product language rather than after a technical layer. `contracts/logic.py` is preferable to a project-wide `services/contracts.py`.
5. General-purpose infrastructure MAY live outside capability modules when its ownership is truly application-wide. Capability-specific infrastructure SHOULD remain with its capability.

The black-box rule concerns ownership and coupling; it does not require runtime isolation or a separately published package.

## 4. Dependency direction

The conceptual dependency direction is:

```text
external system
    ↓
boundary adapter → input → logic → output
                         ↘ errors
```

- Boundary adapters MAY depend on the framework, the module's contracts, logic, and errors.
- Logic MAY depend on input contracts, output contracts, errors, and explicit ports required to perform its work.
- Input and output contracts SHOULD NOT depend on the delivery framework unless the framework type is itself the chosen contract mechanism.
- Logic SHOULD NOT depend on HTTP requests, broker messages, CLI argument objects, or other transport objects.
- Errors MUST describe capability failures. Translation to HTTP status codes, nack behavior, exit codes, or UI messages belongs at the boundary.

Framework-native validation models are allowed. They are contracts, not permission to move transport behavior into logic.

## 5. Boundary and composition

Delivery mechanisms use the ecosystem's clearest boundary name. Examples include `routing`, `routes`, `subscribers`, `commands`, or `handlers`.

1. An application MUST have an identifiable composition point for each delivery mechanism.
2. The composition point MUST register or assemble capabilities; it SHOULD NOT implement capability behavior.
3. Boundary adapters MUST translate external data into module inputs and module outputs into external responses or messages.
4. Transport-specific failure translation MUST remain in the boundary adapter or composition layer.
5. Adding a new delivery mechanism MUST NOT require moving existing capability logic.

Example API composition:

```text
app/
├── routing.py
└── routes/
    └── contracts/
        ├── input/
        ├── output/
        ├── logic.py
        └── errors.py
```

`app/routing.py` owns application-wide route registration. `routes/contracts` owns the contracts capability.

## 6. Nesting

An organization module MAY contain child modules when the path communicates stable ownership:

```text
kafka/
└── ticketing/
    ├── input.py
    ├── output.py
    ├── logic.py
    └── errors.py
```

The following rules apply:

1. A parent name MUST add meaning. A generic parent such as `misc`, `common`, or `features` SHOULD NOT be introduced only to shorten imports.
2. An organization module SHOULD contain composition, explicit exports, documentation, and child modules—not unrelated leaf behavior.
3. If a parent has its own distinct behavior, that behavior SHOULD become a clearly named child capability.
4. Child modules MUST NOT reach into sibling internals. They communicate through public contracts or a parent-owned composition mechanism.
5. Nesting SHOULD stop when another directory level would communicate implementation rather than ownership.

## 7. Scaling a module

DS uses file-to-directory promotion. Start with the smallest useful shape:

```text
payments/
├── input.py
├── output.py
├── logic.py
└── errors.py
```

If inputs grow independently, promote only `input`:

```text
payments/
├── input/
│   ├── single.py
│   └── batch.py
├── output.py
├── logic.py
└── errors.py
```

If logic later contains independently understandable operations, promote `logic` while keeping its public surface stable:

```text
payments/
├── input/
├── output.py
├── logic/
│   ├── normalize.py
│   ├── process.py
│   └── __init__.py
└── errors.py
```

A project MUST NOT pre-create speculative files or directories simply to mirror a large-project template. Promotion SHOULD happen when at least one of these is true:

- the file contains multiple independently named contracts or operations;
- different parts change for different reasons;
- navigation or review is measurably clearer after the split; or
- the host language requires the split for a stable public boundary.

Promotion SHOULD preserve the role name so existing knowledge remains useful.

## 8. Deterministic placement

Place new code with this decision sequence:

1. **Name the capability.** What user, domain, or operational behavior owns the change?
2. **Find or create its module.** If no single module owns it, create one at the closest meaningful parent.
3. **Name the responsibility.** Is it accepted data, exposed data, behavior, or an owned failure?
4. **Choose file or directory.** Use the existing role artifact; promote it only if the local split is justified.
5. **Connect the boundary.** Register transport-specific code at the appropriate composition point.

Two contributors following this sequence SHOULD independently choose the same location.

## 9. Ecosystem adaptation

The semantic names `input`, `output`, `logic`, and `errors` are stable. Their spelling MAY follow ecosystem conventions: for example, an extension, casing convention, package marker, or index file may differ.

A framework profile MAY define:

- where boundary adapters live;
- how routes, subscribers, or commands are composed;
- which native type mechanism represents contracts;
- how module exports are declared; and
- which test and package files the ecosystem requires.

A framework profile MUST NOT redefine the four module responsibilities or weaken the black-box rule.

## 10. Conformance

A project or example is **DEAD Simple-compatible** when all answers below are “yes”:

- [ ] Can every implemented capability be located in one named module?
- [ ] Does every leaf module make input, output, logic, and errors identifiable?
- [ ] Are external callers kept behind an explicit module boundary?
- [ ] Is framework composition separate from capability behavior?
- [ ] Can a role grow from file to directory without moving unrelated capabilities?
- [ ] Do nested paths express ownership rather than generic categorization?

Conformance applies to the structure being claimed. A repository may adopt DS incrementally and identify only a subtree as conformant during migration.

## 11. Non-goals

This specification does not prescribe:

- a framework, language, or package manager;
- domain-driven design, clean architecture, or any other full system architecture;
- storage, dependency injection, concurrency, deployment, or testing strategies;
- whether a module runs in-process or as a service; or
- a universal location for genuinely cross-cutting application infrastructure.

DS can coexist with those decisions. It only specifies capability ownership and the minimum visible responsibilities inside a capability module.

## 12. Versioning

The specification uses semantic versioning:

- **major** changes alter or remove a normative rule;
- **minor** changes add backward-compatible guidance or profiles;
- **patch** changes clarify language without changing conformance.

Until version 1.0.0, feedback from real implementations may produce breaking refinements. Such changes will be documented in release notes and migration guidance.
