import asyncio
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID

from faststream.kafka import KafkaBroker

from app.payments.ingress.input.batch import PaymentBatchRequested
from app.payments.ingress.input.single import PaymentRequested
from app.payments.ingress.routing import BATCH_PAYMENTS_TOPIC, SINGLE_PAYMENTS_TOPIC
from app.settings import Settings


def demo_payments() -> tuple[PaymentRequested, PaymentRequested, PaymentRequested]:
    requested_at = datetime.now(UTC)
    approved = PaymentRequested(
        payment_id=UUID("cf1e8cb5-f53c-4ff2-998f-95af8a29be6c"),
        customer_id="customer-approved",
        amount=Decimal("49.95"),
        currency="EUR",
        payment_method_token="tok_demo_visa",
        requested_at=requested_at,
    )
    batch_approved = PaymentRequested(
        payment_id=UUID("aa2a444e-ac10-45f0-bc97-132f5fd70c25"),
        customer_id="customer-batch-approved",
        amount=Decimal("29.50"),
        currency="EUR",
        payment_method_token="tok_demo_mastercard",
        requested_at=requested_at,
    )
    declined = PaymentRequested(
        payment_id=UUID("81fa64a4-f096-4aa8-8fb7-195f73a825b1"),
        customer_id="customer-declined",
        amount=Decimal("12.00"),
        currency="EUR",
        payment_method_token="tok_demo_decline",
        requested_at=requested_at,
    )
    return approved, batch_approved, declined


async def main() -> None:
    settings = Settings()
    approved, batch_approved, declined = demo_payments()
    batch = PaymentBatchRequested(
        batch_id=UUID("d56d31ab-1251-41c4-bfc4-70f4720f1749"),
        payments=(batch_approved, declined),
        requested_at=approved.requested_at,
    )

    async with KafkaBroker(settings.kafka_url) as broker:
        await broker.publish(
            approved.model_dump(mode="json"),
            topic=SINGLE_PAYMENTS_TOPIC,
        )
        await broker.publish(
            batch.model_dump(mode="json"),
            topic=BATCH_PAYMENTS_TOPIC,
        )

    print("Published one single request and one two-payment batch.")


if __name__ == "__main__":
    asyncio.run(main())
