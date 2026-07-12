# FastAPI contracts API

A small but realistic contract-management API that applies the **DEAD Simple**
project structure to FastAPI. It supports listing, viewing, creating, editing,
and cancelling contracts. Data lives in a deterministic, in-memory repository,
so the example needs no database or external service.

## Why the files are arranged this way

`contracts` is one black-box module. Its public inputs, public outputs, business
logic, domain errors, and storage boundary live together, and its `__init__.py`
declares the surface used by the application. FastAPI-specific routing stays at
the application boundary.

```text
app/
├── main.py                         # application composition
├── routing.py                      # HTTP routes and error translation
└── routes/
    └── contracts/                  # contracts black box
        ├── input/                  # validated commands entering the module
        │   ├── new.py
        │   ├── edit.py
        │   └── cancel.py
        ├── output/                 # stable results leaving the module
        │   ├── contract.py
        │   ├── contract_list.py
        │   └── contract_edit.py
        ├── logic.py                # contract use cases and business rules
        ├── errors.py               # domain failures
        └── storage.py              # replaceable persistence boundary
tests/
└── test_contracts_api.py
```

This keeps framework concerns out of `logic.py`. The logic can be called by an
HTTP route today and by a CLI, queue consumer, or scheduled job later without
changing its contracts.

## Run it

Requires Python 3.11 or newer.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[test]"
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs> for the generated API documentation.

## Try the lifecycle

Create a contract:

```bash
curl -X POST http://127.0.0.1:8000/contracts \
  -H "Content-Type: application/json" \
  -d '{"customer_id":"customer_42","title":"Support plan","value_cents":250000,"currency":"EUR"}'
```

Edit it:

```bash
curl -X PATCH http://127.0.0.1:8000/contracts/contract_0001 \
  -H "Content-Type: application/json" \
  -d '{"value_cents":275000}'
```

Cancel it:

```bash
curl -X POST http://127.0.0.1:8000/contracts/contract_0001/cancel \
  -H "Content-Type: application/json" \
  -d '{"reason":"Customer changed plans"}'
```

## API

| Method | Path | Result |
| --- | --- | --- |
| `GET` | `/contracts` | Contracts ordered by ID |
| `GET` | `/contracts/{contract_id}` | One contract |
| `POST` | `/contracts` | A newly created active contract |
| `PATCH` | `/contracts/{contract_id}` | The updated contract and changed fields |
| `POST` | `/contracts/{contract_id}/cancel` | The cancelled contract |

Unknown contracts return `404`. Duplicate external references and attempts to
edit or re-cancel a cancelled contract return `409`. Pydantic rejects malformed
payloads with FastAPI's standard `422` response.

## Test it

```bash
pytest
ruff check .
```

The test suite resets the repository before every test. Generated identifiers
therefore always begin at `contract_0001`, making the behavior repeatable. The
repository also holds one re-entrant lock across each complete state transition,
so concurrent create, edit, and cancel operations cannot interleave their
read/check/write sequence in this in-memory implementation. `revision` is an
informational change counter, not a client-side compare-and-swap token.
