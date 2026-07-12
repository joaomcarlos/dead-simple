# FastStream payments bridge

A small, realistic event-driven service organized with the **DEAD Simple** project
structure. It accepts individual payments and business batch payloads from Kafka,
normalizes both shapes into one contract, and sends each payment through an internal
RabbitMQ work queue.

This is an architecture example, not a production payment processor. Its provider is
deliberately local and deterministic: a token ending in `_decline` is declined, while
every other token is approved.

## Message flow

```mermaid
flowchart LR
    single["Kafka: payments.requested.v1"] --> ingress["payments/ingress"]
    batch["Kafka: payments.requested-batch.v1"] --> ingress
    ingress --> jobs["RabbitMQ: payments.jobs.v1"]
    jobs --> processing["payments/processing"]
    processing --> results["RabbitMQ: payments.processed.v1"]
```

The batch topic carries a **business batch envelope**. It is intentionally different
from FastStream's `batch=True` consumer option, which batches Kafka records at the
transport layer. Here, one Kafka record contains one to 100 payments and ingress emits
one RabbitMQ job for each payment.

| Channel | Broker | Contract | Purpose |
| --- | --- | --- | --- |
| `payments.requested.v1` | Kafka | `PaymentRequested` | One external payment request |
| `payments.requested-batch.v1` | Kafka | `PaymentBatchRequested` | One ordered business batch |
| `payments.jobs.v1` | RabbitMQ | `PaymentJob` | Normalized internal work item |
| `payments.processed.v1` | RabbitMQ | `PaymentProcessed` | Authorization result |

## Why the folders look this way

`payments` is an organization-only parent module. Its children are independently
understandable black boxes:

```text
app/
├── main.py                         # FastStream CLI entry point
├── routing.py                      # composes both brokers and module routers
├── settings.py                     # environment-owned infrastructure settings
└── payments/
    ├── ingress/                    # Kafka -> normalized job
    │   ├── input/
    │   │   ├── single.py
    │   │   └── batch.py
    │   ├── output/
    │   │   └── job.py
    │   ├── errors.py
    │   ├── logic.py
    │   └── routing.py
    └── processing/                 # normalized job -> authorization result
        ├── input/
        │   └── job.py
        ├── output/
        │   └── result.py
        ├── logic/
        │   ├── gateway.py
        │   └── process.py
        ├── errors.py
        └── routing.py
```

The leaf modules follow the same reading order: **input, output, logic, errors,
routing**. `app/routing.py` is the composition root and the only file that needs to
know Kafka and RabbitMQ belong to the same process. Each child's `__init__.py`
declares the small surface that composition may use.

### DEAD Simple properties in this example

- **Deterministic:** normalization is pure, batch order is preserved, and a payment ID
  always produces the same UUIDv5 job ID. The provider and clock are replaceable.
- **Extendable:** another ingress shape can normalize to `PaymentJob`; another payment
  provider can implement the small `PaymentGateway` protocol.
- **Agnostic:** business logic imports Pydantic contracts and protocols, not broker
  clients. FastStream objects stay in `routing.py` files.
- **Dependable:** Pydantic rejects unknown or malformed fields, duplicate IDs fail a
  batch before publishing, queues and messages are durable, and gateway failures are
  wrapped with payment context. Both consumers explicitly use `NACK_ON_ERROR` so a
  failed handler is eligible for redelivery.
- **Simple:** each leaf module has one job and exposes its complete boundary locally.

The `processing/input/job.py` file deliberately re-exports the contract from
`ingress/output/job.py`. That tiny boundary file makes the consumer's input obvious
without creating a second model that can drift from the producer.

## Run locally

Requirements: Python 3.11+, Docker, and Docker Compose.

```bash
python -m venv .venv
```

Activate the environment, then install the example:

```bash
python -m pip install -e ".[dev]"
docker compose up -d
faststream run app.main:app
```

In another terminal, publish one single request and one two-payment batch:

```bash
python -m scripts.publish_demo
```

RabbitMQ's local management UI is available at
[http://localhost:15672](http://localhost:15672) with `guest` / `guest`. Broker URLs
can be overridden with `PAYMENTS_KAFKA_URL` and `PAYMENTS_RABBIT_URL`. The
separate `PAYMENTS_RABBIT_SPECIFICATION_URL` keeps credentials out of generated
AsyncAPI documents; see [`.env.example`](.env.example).

Stop the brokers with:

```bash
docker compose down
```

## Example input payloads

Single payment:

```json
{
  "payment_id": "cf1e8cb5-f53c-4ff2-998f-95af8a29be6c",
  "customer_id": "customer-approved",
  "amount": "49.95",
  "currency": "EUR",
  "payment_method_token": "tok_demo_visa",
  "requested_at": "2026-07-13T09:30:00Z"
}
```

Business batch:

```json
{
  "batch_id": "d56d31ab-1251-41c4-bfc4-70f4720f1749",
  "requested_at": "2026-07-13T09:30:00Z",
  "payments": [
    {
      "payment_id": "aa2a444e-ac10-45f0-bc97-132f5fd70c25",
      "customer_id": "customer-batch-approved",
      "amount": "29.50",
      "currency": "EUR",
      "payment_method_token": "tok_demo_mastercard",
      "requested_at": "2026-07-13T09:30:00Z"
    },
    {
      "payment_id": "81fa64a4-f096-4aa8-8fb7-195f73a825b1",
      "customer_id": "customer-declined",
      "amount": "12.00",
      "currency": "EUR",
      "payment_method_token": "tok_demo_decline",
      "requested_at": "2026-07-13T09:30:00Z"
    }
  ]
}
```

## Test without brokers

```bash
pytest
ruff check .
mypy app scripts tests
```

The route tests use FastStream's in-memory `TestKafkaBroker` and `TestRabbitBroker`, so
Kafka, RabbitMQ, and Docker remain stopped in CI. The lower-level tests call module
logic directly and inject fixed clocks and gateways.

## Reliability boundary

The example demonstrates structure and broker bridging; it does not claim exactly-once
delivery. A crash after RabbitMQ accepts a job but before Kafka commits its offset can
deliver that job again. Stable `job_id` values give a production consumer an
idempotency key, but this sample does not persist a deduplication ledger. A production
version should also add retry/dead-letter policy, observability, secrets management,
and an outbox or equivalent delivery strategy suited to its guarantees.

## FastStream references

- [Multiple brokers](https://faststream.ag2.ai/latest/release/#multi-broker-support)
- [Broker routers](https://faststream.ag2.ai/latest/getting-started/routers/)
- [In-memory broker testing](https://faststream.ag2.ai/latest/getting-started/publishing/test/)
- [RabbitMQ queue declaration](https://faststream.ag2.ai/latest/rabbit/declare/)
