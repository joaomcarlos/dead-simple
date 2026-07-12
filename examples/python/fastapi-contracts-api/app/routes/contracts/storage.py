from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from copy import deepcopy
from threading import RLock

ContractRecord = dict[str, object]


class ContractRepository:
    """Small in-memory persistence boundary with copy-on-read semantics."""

    def __init__(self) -> None:
        self._records: dict[str, ContractRecord] = {}
        self._next_id = 1
        self._lock = RLock()

    def reset(self) -> None:
        with self._lock:
            self._records.clear()
            self._next_id = 1

    @contextmanager
    def transaction(self) -> Iterator[ContractRepository]:
        """Hold the repository lock across a complete domain state transition."""

        with self._lock:
            yield self

    def reserve_id(self) -> str:
        with self._lock:
            contract_id = f"contract_{self._next_id:04d}"
            self._next_id += 1
            return contract_id

    def add(self, record: ContractRecord) -> ContractRecord:
        with self._lock:
            stored = deepcopy(record)
            self._records[str(stored["id"])] = stored
            return deepcopy(stored)

    def get(self, contract_id: str) -> ContractRecord | None:
        with self._lock:
            record = self._records.get(contract_id)
            return deepcopy(record) if record is not None else None

    def list(self) -> list[ContractRecord]:
        with self._lock:
            return [deepcopy(self._records[key]) for key in sorted(self._records)]

    def replace(self, contract_id: str, record: ContractRecord) -> ContractRecord:
        with self._lock:
            stored = deepcopy(record)
            self._records[contract_id] = stored
            return deepcopy(stored)

    def external_reference_exists(
        self, external_reference: str, *, excluding_id: str | None = None
    ) -> bool:
        with self._lock:
            return any(
                record.get("external_reference") == external_reference
                and contract_id != excluding_id
                for contract_id, record in self._records.items()
            )


repository = ContractRepository()
