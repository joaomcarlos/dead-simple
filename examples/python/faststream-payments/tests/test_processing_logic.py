from datetime import UTC, datetime

import pytest

from app.payments.ingress.input.single import PaymentRequested
from app.payments.ingress.logic import normalize_single
from app.payments.processing.errors import InvalidClockError, PaymentGatewayError
from app.payments.processing.logic.gateway import Authorization
from app.payments.processing.logic.process import process_payment


class ApprovingGateway:
    async def authorize(self, _job: object) -> Authorization:
        return Authorization(status="approved", provider_reference="provider_ref_123")


class BrokenGateway:
    async def authorize(self, _job: object) -> Authorization:
        raise TimeoutError("provider timeout")


async def test_processing_uses_injected_gateway_and_clock(payment: PaymentRequested) -> None:
    job = normalize_single(payment)
    processed_at = datetime(2026, 7, 13, 9, 31, tzinfo=UTC)

    result = await process_payment(
        job,
        gateway=ApprovingGateway(),
        clock=lambda: processed_at,
    )

    assert result.job_id == job.job_id
    assert result.payment_id == job.payment_id
    assert result.status == "approved"
    assert result.provider_reference == "provider_ref_123"
    assert result.processed_at == processed_at


async def test_processing_wraps_gateway_failures(payment: PaymentRequested) -> None:
    job = normalize_single(payment)

    with pytest.raises(PaymentGatewayError) as exc_info:
        await process_payment(
            job,
            gateway=BrokenGateway(),
            clock=lambda: datetime.now(UTC),
        )

    assert exc_info.value.payment_id == payment.payment_id
    assert isinstance(exc_info.value.__cause__, TimeoutError)


async def test_processing_rejects_naive_clock(payment: PaymentRequested) -> None:
    with pytest.raises(InvalidClockError):
        await process_payment(
            normalize_single(payment),
            gateway=ApprovingGateway(),
            clock=lambda: datetime(2026, 7, 13, 9, 31),
        )
