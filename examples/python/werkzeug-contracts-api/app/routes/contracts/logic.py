"""Contract use cases and lifecycle rules."""

from __future__ import annotations

from app.routes.contracts.errors import (
    CancelledContractCannotBeEdited,
    ContractAlreadyCancelled,
    ContractNotFound,
)
from app.routes.contracts.input.cancel import CancelContractInput
from app.routes.contracts.input.edit import EditContractInput
from app.routes.contracts.input.new import NewContractInput
from app.routes.contracts.storage import ContractRecord, ContractStore


class ContractsService:
    """The public application boundary for the contracts module."""

    def __init__(self, store: ContractStore) -> None:
        self._store = store

    def list_contracts(self) -> list[ContractRecord]:
        return self._store.list()

    def get_contract(self, contract_id: str) -> ContractRecord:
        record = self._store.get(contract_id)
        if record is None:
            raise ContractNotFound(contract_id)
        return record

    def create_contract(self, command: NewContractInput) -> ContractRecord:
        record = ContractRecord(
            id=self._store.next_id(),
            customer_id=command["customer_id"],
            title=command["title"],
            value_cents=command["value_cents"],
            effective_on=command["effective_on"],
            status="active",
            cancellation_reason=None,
            revision=1,
        )
        return self._store.save(record)

    def edit_contract(
        self, contract_id: str, command: EditContractInput
    ) -> tuple[ContractRecord, list[str]]:
        record = self.get_contract(contract_id)
        if record["status"] == "cancelled":
            raise CancelledContractCannotBeEdited(contract_id)

        changed_fields: list[str] = []
        if "title" in command and record["title"] != command["title"]:
            record["title"] = command["title"]
            changed_fields.append("title")
        if (
            "value_cents" in command
            and record["value_cents"] != command["value_cents"]
        ):
            record["value_cents"] = command["value_cents"]
            changed_fields.append("value_cents")
        if (
            "effective_on" in command
            and record["effective_on"] != command["effective_on"]
        ):
            record["effective_on"] = command["effective_on"]
            changed_fields.append("effective_on")

        if changed_fields:
            record["revision"] += 1
            record = self._store.save(record)
        return record, changed_fields

    def cancel_contract(
        self, contract_id: str, command: CancelContractInput
    ) -> ContractRecord:
        record = self.get_contract(contract_id)
        if record["status"] == "cancelled":
            raise ContractAlreadyCancelled(contract_id)

        record["status"] = "cancelled"
        record["cancellation_reason"] = command["reason"]
        record["revision"] += 1
        return self._store.save(record)
