"""Public representation of a contract edit result."""

from typing import TypedDict

from app.routes.contracts.output.contract import ContractOutput, contract_output
from app.routes.contracts.storage import ContractRecord


class ContractEditOutput(TypedDict):
    contract: ContractOutput
    changed_fields: list[str]


def contract_edit_output(
    record: ContractRecord, changed_fields: list[str]
) -> ContractEditOutput:
    return ContractEditOutput(
        contract=contract_output(record), changed_fields=changed_fields
    )
