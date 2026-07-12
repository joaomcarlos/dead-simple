# Examples

These applications show the same DEAD Simple responsibilities under different boundaries. Every example is self-contained: create its environment inside its directory, install its dependencies, and use the commands in its README.

| Language | Framework | Capability | What to study |
| --- | --- | --- | --- |
| Python | [Werkzeug](python/werkzeug-contracts-api) | Contract management | Explicit WSGI routing and `TypedDict` contracts with very little framework abstraction. |
| Python | [FastAPI](python/fastapi-contracts-api) | Contract management | Pydantic contracts and route composition while preserving the same capability shape. |
| Python | [FastStream](python/faststream-payments) | Payment processing | Nested event modules, single/batch normalization, and different external and internal brokers. |

The examples favor transparency over production infrastructure. In-memory stores and test publishers make the behavior deterministic; the module boundaries are intended to survive when those adapters are replaced.
