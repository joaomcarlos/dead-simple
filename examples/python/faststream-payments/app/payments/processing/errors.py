from uuid import UUID


class PaymentProcessingError(RuntimeError):
    """Base error for failures inside the processing black box."""


class PaymentGatewayError(PaymentProcessingError):
    """Wrap an infrastructure-specific gateway failure with payment context."""

    def __init__(self, payment_id: UUID) -> None:
        self.payment_id = payment_id
        super().__init__(f"gateway failed while authorizing payment {payment_id}")


class InvalidClockError(PaymentProcessingError):
    """Raised when an injected clock returns a naive timestamp."""

    def __init__(self) -> None:
        super().__init__("processing clock must return a timezone-aware datetime")
