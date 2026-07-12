"""Public representation of a contract collection."""

from typing import TypedDict

from app.routes.contracts.output.contract import ContractOutput, contract_output
from app.routes.contracts.storage import ContractRecord


class ContractListOutput(TypedDict):
    items: list[ContractOutput]
    count: int


def contract_list_output(records: list[ContractRecord]) -> ContractListOutput:
    items = [contract_output(record) for record in records]
    return ContractListOutput(items=items, count=len(items))
