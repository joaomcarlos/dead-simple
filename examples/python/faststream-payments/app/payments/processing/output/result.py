from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PaymentProcessed(BaseModel):
    """Result emitted after a normalized payment job is authorized."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    job_id: UUID
    payment_id: UUID
    status: Literal["approved", "declined"]
    provider_reference: str = Field(min_length=1, max_length=64)
    processed_at: datetime

    @field_validator("processed_at")
    @classmethod
    def processed_at_must_have_timezone(cls, value: datetime) -> datetime:
        if value.utcoffset() is None:
            raise ValueError("processed_at must include a timezone")
        return value
