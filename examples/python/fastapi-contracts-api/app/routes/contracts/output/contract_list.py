from pydantic import BaseModel, ConfigDict

from app.routes.contracts.output.contract import Contract


class ContractList(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    items: tuple[Contract, ...]
    total: int
