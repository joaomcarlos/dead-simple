from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

import pytest

from app.payments.ingress.input.single import PaymentRequested


@pytest.fixture
def requested_at() -> datetime:
    return datetime(2026, 7, 13, 9, 30, tzinfo=UTC)


@pytest.fixture
def payment(requested_at: datetime) -> PaymentRequested:
    return PaymentRequested(
        payment_id=UUID("4f81a182-0759-48d0-a15d-dfae67bc40f1"),
        customer_id="customer-42",
        amount=Decimal("49.95"),
        currency="EUR",
        payment_method_token="tok_demo_visa",
        requested_at=requested_at,
    )
