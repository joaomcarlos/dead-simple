from collections import Counter
from typing import Literal
from uuid import NAMESPACE_URL, UUID, uuid5

from app.payments.ingress.errors import DuplicatePaymentError
from app.payments.ingress.input.batch import PaymentBatchRequested
from app.payments.ingress.input.single import PaymentRequested
from app.payments.ingress.output.job import PaymentJob


def payment_job_id(payment_id: UUID) -> UUID:
    """Return a stable id so retries normalize to the same work item."""

    return uuid5(NAMESPACE_URL, f"dead-simple:payment-job:{payment_id}")


def normalize_single(payment: PaymentRequested) -> PaymentJob:
    return _to_job(payment, source="single", batch_id=None, batch_position=None)


def normalize_batch(batch: PaymentBatchRequested) -> tuple[PaymentJob, ...]:
    counts = Counter(payment.payment_id for payment in batch.payments)
    duplicates = (payment_id for payment_id, count in counts.items() if count > 1)
    duplicate_ids = tuple(duplicates)
    if duplicate_ids:
        raise DuplicatePaymentError(duplicate_ids)

    return tuple(
        _to_job(
            payment,
            source="batch",
            batch_id=batch.batch_id,
            batch_position=position,
        )
        for position, payment in enumerate(batch.payments)
    )


def _to_job(
    payment: PaymentRequested,
    *,
    source: Literal["single", "batch"],
    batch_id: UUID | None,
    batch_position: int | None,
) -> PaymentJob:
    return PaymentJob(
        job_id=payment_job_id(payment.payment_id),
        payment_id=payment.payment_id,
        batch_id=batch_id,
        batch_position=batch_position,
        source=source,
        customer_id=payment.customer_id,
        amount=payment.amount,
        currency=payment.currency,
        payment_method_token=payment.payment_method_token,
        requested_at=payment.requested_at,
    )
