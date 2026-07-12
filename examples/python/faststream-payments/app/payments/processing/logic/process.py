from collections.abc import Callable
from datetime import UTC, datetime

from app.payments.processing.errors import InvalidClockError, PaymentGatewayError
from app.payments.processing.input.job import PaymentJob
from app.payments.processing.logic.gateway import PaymentGateway
from app.payments.processing.output.result import PaymentProcessed

Clock = Callable[[], datetime]


def utc_now() -> datetime:
    return datetime.now(UTC)


async def process_payment(
    job: PaymentJob,
    *,
    gateway: PaymentGateway,
    clock: Clock,
) -> PaymentProcessed:
    try:
        authorization = await gateway.authorize(job)
    except Exception as exc:
        raise PaymentGatewayError(job.payment_id) from exc

    processed_at = clock()
    if processed_at.utcoffset() is None:
        raise InvalidClockError

    return PaymentProcessed(
        job_id=job.job_id,
        payment_id=job.payment_id,
        status=authorization.status,
        provider_reference=authorization.provider_reference,
        processed_at=processed_at,
    )
