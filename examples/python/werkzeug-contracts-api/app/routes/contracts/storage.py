"""Private persistence implementation for the contracts module."""

from __future__ import annotations

from typing import Literal, TypedDict


class ContractRecord(TypedDict):
    id: str
    customer_id: str
    title: str
    value_cents: int
    effective_on: str
    status: Literal["active", "cancelled"]
    cancellation_reason: str | None
    revision: int


class ContractStore:
    """A deterministic in-memory store that returns defensive copies."""

    def __init__(self) -> None:
        self._records: dict[str, ContractRecord] = {}
        self._next_id = 1

    def next_id(self) -> str:
        contract_id = f"ctr_{self._next_id:04d}"
        self._next_id += 1
        return contract_id

    def save(self, record: ContractRecord) -> ContractRecord:
        saved = record.copy()
        self._records[record["id"]] = saved
        return saved.copy()

    def get(self, contract_id: str) -> ContractRecord | None:
        record = self._records.get(contract_id)
        return record.copy() if record is not None else None

    def list(self) -> list[ContractRecord]:
        return [record.copy() for record in self._records.values()]
