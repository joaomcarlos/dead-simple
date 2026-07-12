from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.payments.ingress.input.single import PaymentRequested


class PaymentBatchRequested(BaseModel):
    """A business batch envelope accepted on the batch-payment Kafka topic."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    batch_id: UUID
    payments: tuple[PaymentRequested, ...] = Field(min_length=1, max_length=100)
    requested_at: datetime

    @field_validator("requested_at")
    @classmethod
    def requested_at_must_have_timezone(cls, value: datetime) -> datetime:
        if value.utcoffset() is None:
            raise ValueError("requested_at must include a timezone")
        return value
