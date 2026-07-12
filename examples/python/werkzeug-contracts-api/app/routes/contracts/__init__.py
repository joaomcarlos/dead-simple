"""Public boundary of the contracts module black box."""

from app.routes.contracts.errors import (
    CancelledContractCannotBeEdited,
    ContractAlreadyCancelled,
    ContractNotFound,
    ContractsError,
    InvalidContractInput,
)
from app.routes.contracts.input.cancel import parse_cancel_contract
from app.routes.contracts.input.edit import parse_edit_contract
from app.routes.contracts.input.new import parse_new_contract
from app.routes.contracts.logic import ContractsService
from app.routes.contracts.output.contract import contract_output
from app.routes.contracts.output.contract_edit import contract_edit_output
from app.routes.contracts.output.contract_list import contract_list_output
from app.routes.contracts.storage import ContractStore


def create_contracts_service() -> ContractsService:
    """Compose the capability with its private in-memory persistence."""

    return ContractsService(ContractStore())


__all__ = [
    "CancelledContractCannotBeEdited",
    "ContractAlreadyCancelled",
    "ContractNotFound",
    "ContractsError",
    "ContractsService",
    "InvalidContractInput",
    "contract_edit_output",
    "contract_list_output",
    "contract_output",
    "create_contracts_service",
    "parse_cancel_contract",
    "parse_edit_contract",
    "parse_new_contract",
]
