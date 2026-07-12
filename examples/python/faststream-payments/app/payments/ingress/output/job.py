from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Self
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)


class PaymentJob(BaseModel):
    """Normalized contract published to the internal RabbitMQ work queue."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
    )

    job_id: UUID
    payment_id: UUID
    batch_id: UUID | None
    batch_position: int | None = Field(default=None, ge=0)
    source: Literal["single", "batch"]
    customer_id: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)
    ]
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    payment_method_token: Annotated[str, StringConstraints(min_length=1, max_length=128)] = Field(
        repr=False
    )
    requested_at: datetime

    @field_validator("payment_method_token")
    @classmethod
    def token_must_be_valid(cls, value: str) -> str:
        if not value.strip() or value != value.strip():
            raise ValueError("payment_method_token must be non-blank and unpadded")
        return value

    @field_validator("requested_at")
    @classmethod
    def requested_at_must_have_timezone(cls, value: datetime) -> datetime:
        if value.utcoffset() is None:
            raise ValueError("requested_at must include a timezone")
        return value

    @model_validator(mode="after")
    def source_must_match_batch_metadata(self) -> Self:
        has_batch_metadata = self.batch_id is not None and self.batch_position is not None
        has_no_batch_metadata = self.batch_id is None and self.batch_position is None
        if self.source == "batch" and not has_batch_metadata:
            raise ValueError("batch jobs require batch_id and batch_position")
        if self.source == "single" and not has_no_batch_metadata:
            raise ValueError("single jobs cannot carry batch metadata")
        return self
