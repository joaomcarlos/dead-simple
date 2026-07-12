"""Failures that may cross the contracts module boundary."""


class ContractsError(Exception):
    """Base error carrying a stable capability code and message."""

    code = "contracts_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidContractInput(ContractsError):
    code = "invalid_contract_input"


class ContractNotFound(ContractsError):
    code = "contract_not_found"

    def __init__(self, contract_id: str) -> None:
        super().__init__(f"Contract '{contract_id}' was not found.")


class ContractAlreadyCancelled(ContractsError):
    code = "contract_already_cancelled"

    def __init__(self, contract_id: str) -> None:
        super().__init__(f"Contract '{contract_id}' is already cancelled.")


class CancelledContractCannotBeEdited(ContractsError):
    code = "cancelled_contract_cannot_be_edited"

    def __init__(self, contract_id: str) -> None:
        super().__init__(f"Cancelled contract '{contract_id}' cannot be edited.")
