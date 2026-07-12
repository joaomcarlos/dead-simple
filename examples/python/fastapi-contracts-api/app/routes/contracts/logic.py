from app.routes.contracts.errors import (
    ContractAlreadyCancelledError,
    ContractConflictError,
    ContractNotFoundError,
)
from app.routes.contracts.input.cancel import CancelContract
from app.routes.contracts.input.edit import EditContract
from app.routes.contracts.input.new import NewContract
from app.routes.contracts.output.contract import Contract, ContractStatus
from app.routes.contracts.output.contract_edit import ContractEdit
from app.routes.contracts.output.contract_list import ContractList
from app.routes.contracts.storage import ContractRecord, repository


def _contract_from(record: ContractRecord) -> Contract:
    return Contract.model_validate(record)


def _require_contract(contract_id: str) -> ContractRecord:
    record = repository.get(contract_id)
    if record is None:
        raise ContractNotFoundError(contract_id)
    return record


def _require_unique_reference(
    external_reference: str | None, *, excluding_id: str | None = None
) -> None:
    if external_reference is not None and repository.external_reference_exists(
        external_reference, excluding_id=excluding_id
    ):
        raise ContractConflictError(
            f"External reference '{external_reference}' is already in use"
        )


def list_contracts() -> ContractList:
    contracts = tuple(_contract_from(record) for record in repository.list())
    return ContractList(items=contracts, total=len(contracts))


def view_contract(contract_id: str) -> Contract:
    return _contract_from(_require_contract(contract_id))


def create_contract(payload: NewContract) -> Contract:
    with repository.transaction():
        _require_unique_reference(payload.external_reference)
        record: ContractRecord = {
            "id": repository.reserve_id(),
            **payload.model_dump(),
            "status": ContractStatus.ACTIVE,
            "cancellation_reason": None,
            "revision": 1,
        }
        return _contract_from(repository.add(record))


def edit_contract(contract_id: str, payload: EditContract) -> ContractEdit:
    with repository.transaction():
        record = _require_contract(contract_id)
        if record["status"] == ContractStatus.CANCELLED:
            raise ContractAlreadyCancelledError(contract_id)

        changes = payload.model_dump(exclude_unset=True)
        _require_unique_reference(
            changes.get("external_reference"), excluding_id=contract_id
        )

        changed_fields = tuple(
            sorted(
                field for field, value in changes.items() if record.get(field) != value
            )
        )
        if changed_fields:
            record.update({field: changes[field] for field in changed_fields})
            record["revision"] = int(record["revision"]) + 1
            repository.replace(contract_id, record)

        return ContractEdit(
            contract=_contract_from(record),
            changed_fields=changed_fields,
        )


def cancel_contract(contract_id: str, payload: CancelContract) -> Contract:
    with repository.transaction():
        record = _require_contract(contract_id)
        if record["status"] == ContractStatus.CANCELLED:
            raise ContractAlreadyCancelledError(contract_id)

        record["status"] = ContractStatus.CANCELLED
        record["cancellation_reason"] = payload.reason
        record["revision"] = int(record["revision"]) + 1
        return _contract_from(repository.replace(contract_id, record))
