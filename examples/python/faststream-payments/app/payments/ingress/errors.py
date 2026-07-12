from collections.abc import Iterable
from uuid import UUID


class PaymentIngressError(ValueError):
    """Base error raised while normalizing incoming payment requests."""


class DuplicatePaymentError(PaymentIngressError):
    """Raised when one business batch contains the same payment more than once."""

    def __init__(self, payment_ids: Iterable[UUID]) -> None:
        self.payment_ids = tuple(sorted(set(payment_ids), key=str))
        duplicates = ", ".join(str(payment_id) for payment_id in self.payment_ids)
        super().__init__(f"batch contains duplicate payment ids: {duplicates}")
