class ContractError(Exception):
    """Base class for expected contract-domain failures."""


class ContractNotFoundError(ContractError):
    def __init__(self, contract_id: str) -> None:
        super().__init__(f"Contract '{contract_id}' was not found")


class ContractConflictError(ContractError):
    pass


class ContractAlreadyCancelledError(ContractError):
    def __init__(self, contract_id: str) -> None:
        super().__init__(f"Contract '{contract_id}' is already cancelled")
