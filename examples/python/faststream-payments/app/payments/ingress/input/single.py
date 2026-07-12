from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


class PaymentRequested(BaseModel):
    """Contract accepted on the single-payment Kafka topic."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        hide_input_in_errors=True,
    )

    payment_id: UUID
    customer_id: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)
    ]
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    payment_method_token: Annotated[str, StringConstraints(min_length=1, max_length=128)] = Field(
        repr=False
    )
    requested_at: datetime

    @field_validator("requested_at")
    @classmethod
    def requested_at_must_have_timezone(cls, value: datetime) -> datetime:
        if value.utcoffset() is None:
            raise ValueError("requested_at must include a timezone")
        return value

    @field_validator("payment_method_token")
    @classmethod
    def token_must_not_contain_outer_whitespace(cls, value: str) -> str:
        if not value.strip() or value != value.strip():
            raise ValueError("payment_method_token must be non-blank and unpadded")
        return value
