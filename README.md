# DEAD Simple

> A deterministic, extendable, agnostic, dependable, and simple way to structure software by capability.

[![Examples](https://github.com/joaomcarlos/dead-simple/actions/workflows/examples.yml/badge.svg)](https://github.com/joaomcarlos/dead-simple/actions/workflows/examples.yml)
[![Specification](https://img.shields.io/badge/spec-0.1.0-6f42c1)](SPEC.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

DEAD Simple (DS) is a small project-structure pattern built around one rule:

**Put each capability in one module that behaves like a black box.**

Instead of scattering a feature across global `controllers`, `services`, `models`, and `schemas` folders, DS keeps its inputs, outputs, logic, and errors together. The result is a codebase where a path tells you what the code does and a change has an obvious home.

- [Why DEAD Simple?](#why-dead-simple)
- [The pattern in 30 seconds](#the-pattern-in-30-seconds)
- [Rules](#rules)
- [Examples](#examples)
- [Adopting DS](#adopting-ds)
- [Full specification](SPEC.md)

## Why DEAD Simple?

| Principle | What it means in a project |
| --- | --- |
| **Deterministic** | Given a capability and a responsibility, its location is predictable. |
| **Extendable** | A file can become a directory without reorganizing unrelated code. |
| **Agnostic** | The pattern works with different languages, frameworks, and delivery mechanisms. |
| **Dependable** | Boundaries, contracts, errors, and ownership are explicit. |
| **Simple** | Start with four roles and add structure only when the module earns it. |

DS optimizes for the questions developers ask every day:

- Where does this feature live?
- What can enter and leave it?
- Where is its behavior implemented?
- Which failures does it own?
- How can it grow without a project-wide reshuffle?

## The pattern in 30 seconds

A small capability is a leaf module with four roles:

```text
contracts/
├── input.py       # data accepted by the capability
├── output.py      # data exposed by the capability
├── logic.py       # decisions and orchestration
└── errors.py      # failures owned by the capability
```

When one role grows, promote only that file to a same-named directory:

```text
contracts/
├── input/
│   ├── new.py
│   ├── edit.py
│   └── cancel.py
├── output/
│   ├── contract.py
│   ├── contract_list.py
│   └── contract_edit.py
├── logic/
│   ├── create.py
│   ├── read.py
│   └── update.py
└── errors.py
```

Modules may be nested when a capability is naturally part of a larger boundary:

```text
kafka/
└── ticketing/
    ├── input.py
    ├── output.py
    ├── logic.py
    └── errors.py
```

The name of the boundary adapter follows the application. An HTTP API can compose capability routes in `app/routing.py`; an event-driven app can compose subscribers and publishers there. The module's four responsibilities remain recognizable.

```mermaid
flowchart LR
    A["Boundary adapter<br/>HTTP, events, CLI, jobs"] --> B["input<br/>accepted contracts"]
    B --> C["logic<br/>capability behavior"]
    C --> D["output<br/>exposed contracts"]
    C -. "owned failures" .-> E["errors"]
    F["app/routing<br/>composition"] --> A
```

## Rules

1. **Organize by capability.** A module is named for what the system does: `contracts`, `payments`, or `ticketing`—not for a technical layer.
2. **Treat the module as a black box.** Other modules use its declared boundary; they do not reach into its internal implementation.
3. **Give every leaf module four explicit roles.** `input`, `output`, `logic`, and `errors` may each be a file or a directory.
4. **Keep composition at the boundary.** Framework routing, subscriptions, commands, and application wiring translate external traffic into module inputs and module outputs back into external responses.
5. **Grow locally.** Promote a crowded file into a same-named directory. Do not pre-create empty layers or reorganize the whole project.
6. **Nest only for real ownership.** Parent modules group related child capabilities; they are not miscellaneous dumping grounds.
7. **Use ecosystem-native spelling.** Python may use `snake_case`; another ecosystem may use a different filename convention. The responsibilities matter more than the punctuation.

The normative rules, dependency direction, conformance checklist, and scaling guidance live in the [DEAD Simple specification](SPEC.md).

## An HTTP example

For an API with a `contracts` route, DS makes the capability visible as one unit:

```text
app/
├── routing.py
└── routes/
    └── contracts/
        ├── input/
        │   ├── new.py
        │   ├── edit.py
        │   └── cancel.py
        ├── output/
        │   ├── contract.py
        │   ├── contract_list.py
        │   └── contract_edit.py
        ├── logic.py
        └── errors.py
```

Listing and viewing contracts need no body input contract. Creating, editing, and cancelling do. All five operations use the same capability logic and expose deliberate output contracts.

## Examples

The examples are intentionally small enough to read in one sitting but complete enough to run and test.

| Example | Boundary contracts | Scenario |
| --- | --- | --- |
| [Werkzeug contracts API](examples/python/werkzeug-contracts-api) | Python `TypedDict` | A raw WSGI API to list, view, create, edit, and cancel contracts. |
| [FastAPI contracts API](examples/python/fastapi-contracts-api) | Pydantic models | The same capability expressed with validation and generated OpenAPI. |
| [FastStream payments](examples/python/faststream-payments) | Pydantic event models | Single and batch Kafka payment events normalized onto an internal RabbitMQ queue. |

Each example has its own setup instructions and tests. Start with Werkzeug to see the pattern without framework conveniences, compare FastAPI to see what changes at the boundary, and then use FastStream to see DS applied beyond request/response APIs.

## Adopting DS

You do not need a rewrite.

1. Pick one capability you can name without using a technical-layer word.
2. Move its accepted contracts, exposed contracts, behavior, and owned failures into one module.
3. Leave framework wiring in a boundary adapter such as `routing.py`.
4. Replace imports into the module's internals with an explicit public boundary.
5. Repeat when neighboring capabilities change; stop when further movement would not improve ownership.

A useful litmus test is: **could a new contributor find the code for a capability by guessing one path?** If yes, the structure is doing its job.

## What DS does not prescribe

DS is not an application framework, package manager, architecture, or claim that every concern fits four files. It does not choose your database, dependency-injection style, testing strategy, deployment topology, or domain-modeling method. Infrastructure adapters, configuration, migrations, and shared platform code may exist beside capability modules when their ownership is genuinely application-wide.

DS only standardizes the part that most projects otherwise leave accidental: where a capability and its boundary live.

## Project status

The specification is currently **0.1.0**: usable, documented, and open to feedback while the vocabulary and cross-language profiles mature. Backward-incompatible specification changes will be called out in release notes.

Have a framework or language you want represented? Read [CONTRIBUTING.md](CONTRIBUTING.md) and propose a focused example.

## License

DEAD Simple and its examples are available under the [MIT License](LICENSE).
