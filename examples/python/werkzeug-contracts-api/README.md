# Werkzeug contracts API

A deliberately small contract-management API built directly on
[Werkzeug](https://werkzeug.palletsprojects.com/). It demonstrates the DEAD
Simple project structure without a framework hiding the HTTP boundary.

The API can list, view, create, edit, and cancel contracts. Data is kept in
memory, IDs are allocated sequentially (`ctr_0001`, `ctr_0002`, ...), and the
application starts empty on every process start.

## Structure

```text
app/
├── routing.py                       # HTTP routes and error translation
└── routes/
    └── contracts/                   # Contracts module black box
        ├── input/                   # TypedDict contracts + plain-data validation
        │   ├── new.py
        │   ├── edit.py
        │   └── cancel.py
        ├── output/                  # Outgoing TypedDict contracts + mapping
        │   ├── contract.py
        │   ├── contract_list.py
        │   └── contract_edit.py
        ├── errors.py                # Module-specific failures
        ├── logic.py                 # Use cases and lifecycle rules
        └── storage.py               # Replaceable in-memory persistence
```

The `contracts` directory is the module boundary. HTTP decoding stays in
`app/routing.py`; plain data enters through `input`, operations run through
`logic`, and public data leaves through `output`. The module's `__init__.py`
declares those public exports while storage stays private. Routing composes the
black box into an HTTP application and knows nothing about record layout.

## Run it

Requires Python 3.11 or newer.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python -c "from werkzeug.serving import run_simple; from app.routing import application; run_simple('127.0.0.1', 8000, application)"
```

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/contracts` | List contracts in creation order |
| `GET` | `/contracts/<contract_id>` | View one contract |
| `POST` | `/contracts` | Create a contract |
| `PATCH` | `/contracts/<contract_id>` | Edit an active contract |
| `POST` | `/contracts/<contract_id>/cancel` | Cancel an active contract |

Create a contract:

```bash
curl -i http://localhost:8000/contracts \
  -H "Content-Type: application/json" \
  -d '{"customer_id":"cus_42","title":"Annual support","value_cents":240000,"effective_on":"2026-08-01"}'
```

Edit it:

```bash
curl -i -X PATCH http://localhost:8000/contracts/ctr_0001 \
  -H "Content-Type: application/json" \
  -d '{"title":"Annual priority support","value_cents":300000}'
```

Cancel it:

```bash
curl -i -X POST http://localhost:8000/contracts/ctr_0001/cancel \
  -H "Content-Type: application/json" \
  -d '{"reason":"Customer consolidated vendors"}'
```

Error responses use one stable shape:

```json
{
  "error": {
    "code": "contract_not_found",
    "message": "Contract 'ctr_9999' was not found."
  }
}
```

## Test it

```bash
pytest
mypy app
```

The tests exercise the full WSGI boundary, including validation, deterministic
IDs, edits, cancellation rules, missing resources, and HTTP method handling.
