from pydantic import BaseModel, ConfigDict

from app.routes.contracts.output.contract import Contract


class ContractEdit(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    contract: Contract
    changed_fields: tuple[str, ...]
