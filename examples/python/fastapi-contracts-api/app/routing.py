from fastapi import APIRouter, HTTPException, status

from app.routes.contracts import (
    CancelContract,
    Contract,
    ContractAlreadyCancelledError,
    ContractConflictError,
    ContractEdit,
    ContractList,
    ContractNotFoundError,
    EditContract,
    NewContract,
)
from app.routes.contracts import (
    cancel_contract as cancel_contract_use_case,
)
from app.routes.contracts import (
    create_contract as create_contract_use_case,
)
from app.routes.contracts import (
    edit_contract as edit_contract_use_case,
)
from app.routes.contracts import (
    list_contracts as list_contracts_use_case,
)
from app.routes.contracts import (
    view_contract as view_contract_use_case,
)

router = APIRouter(prefix="/contracts", tags=["contracts"])


def _translate_domain_error(error: Exception) -> HTTPException:
    if isinstance(error, ContractNotFoundError):
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
    if isinstance(error, (ContractConflictError, ContractAlreadyCancelledError)):
        return HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
    raise error


@router.get("", response_model=ContractList)
def list_contracts() -> ContractList:
    return list_contracts_use_case()


@router.get("/{contract_id}", response_model=Contract)
def view_contract(contract_id: str) -> Contract:
    try:
        return view_contract_use_case(contract_id)
    except ContractNotFoundError as error:
        raise _translate_domain_error(error) from error


@router.post("", response_model=Contract, status_code=status.HTTP_201_CREATED)
def create_contract(payload: NewContract) -> Contract:
    try:
        return create_contract_use_case(payload)
    except ContractConflictError as error:
        raise _translate_domain_error(error) from error


@router.patch("/{contract_id}", response_model=ContractEdit)
def edit_contract(contract_id: str, payload: EditContract) -> ContractEdit:
    try:
        return edit_contract_use_case(contract_id, payload)
    except (
        ContractNotFoundError,
        ContractConflictError,
        ContractAlreadyCancelledError,
    ) as error:
        raise _translate_domain_error(error) from error


@router.post("/{contract_id}/cancel", response_model=Contract)
def cancel_contract(contract_id: str, payload: CancelContract) -> Contract:
    try:
        return cancel_contract_use_case(contract_id, payload)
    except (ContractNotFoundError, ContractAlreadyCancelledError) as error:
        raise _translate_domain_error(error) from error
