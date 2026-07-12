from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class ContractStatus(StrEnum):
    ACTIVE = "active"
    CANCELLED = "cancelled"


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    customer_id: str
    title: str
    value_cents: int
    currency: str
    external_reference: str | None
    status: ContractStatus
    cancellation_reason: str | None
    revision: int
