from datetime import datetime
from uuid import UUID

import pytest
from pydantic import ValidationError

from app.payments.ingress.errors import DuplicatePaymentError
from app.payments.ingress.input.batch import PaymentBatchRequested
from app.payments.ingress.input.single import PaymentRequested
from app.payments.ingress.logic import normalize_batch, normalize_single, payment_job_id
from app.payments.ingress.output.job import PaymentJob


def test_single_normalization_is_deterministic(payment: PaymentRequested) -> None:
    first = normalize_single(payment)
    second = normalize_single(payment)

    assert first == second
    assert first.job_id == payment_job_id(payment.payment_id)
    assert first.source == "single"
    assert first.batch_id is None
    assert first.batch_position is None


def test_batch_normalizes_in_payload_order(
    payment: PaymentRequested,
    requested_at: datetime,
) -> None:
    second_payment = payment.model_copy(
        update={"payment_id": UUID("0c665e31-45fc-4c94-95b1-a121d49449ba")},
    )
    batch_id = UUID("cb7eeec9-93f4-4f6b-b962-a65504d5d71c")
    batch = PaymentBatchRequested(
        batch_id=batch_id,
        payments=(payment, second_payment),
        requested_at=requested_at,
    )

    jobs = normalize_batch(batch)

    assert [job.payment_id for job in jobs] == [payment.payment_id, second_payment.payment_id]
    assert [job.batch_position for job in jobs] == [0, 1]
    assert all(job.batch_id == batch_id and job.source == "batch" for job in jobs)


def test_batch_rejects_duplicate_payment_ids(
    payment: PaymentRequested,
    requested_at: datetime,
) -> None:
    batch = PaymentBatchRequested(
        batch_id=UUID("cb7eeec9-93f4-4f6b-b962-a65504d5d71c"),
        payments=(payment, payment),
        requested_at=requested_at,
    )

    with pytest.raises(DuplicatePaymentError) as exc_info:
        normalize_batch(batch)

    assert exc_info.value.payment_ids == (payment.payment_id,)


@pytest.mark.parametrize(
    "changes",
    [
        {"amount": "0"},
        {"customer_id": "   "},
        {"currency": "eur"},
        {"payment_method_token": " padded "},
        {"requested_at": "2026-07-13T09:30:00"},
        {"source": "batch"},
        {"batch_id": "cb7eeec9-93f4-4f6b-b962-a65504d5d71c", "batch_position": 0},
    ],
)
def test_internal_job_rejects_malformed_direct_publishers(
    payment: PaymentRequested,
    changes: dict[str, object],
) -> None:
    payload = normalize_single(payment).model_dump()

    with pytest.raises(ValidationError):
        PaymentJob.model_validate(payload | changes)
