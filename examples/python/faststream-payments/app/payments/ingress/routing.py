from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from faststream import AckPolicy
from faststream.kafka import KafkaRouter

from app.payments.ingress.input.batch import PaymentBatchRequested
from app.payments.ingress.input.single import PaymentRequested
from app.payments.ingress.logic import normalize_batch, normalize_single
from app.payments.ingress.output.job import PaymentJob

SINGLE_PAYMENTS_TOPIC = "payments.requested.v1"
BATCH_PAYMENTS_TOPIC = "payments.requested-batch.v1"
KAFKA_CONSUMER_GROUP = "payments-ingress-v1"

PublishJob = Callable[[PaymentJob], Awaitable[Any]]


@dataclass(frozen=True)
class IngressRoutes:
    router: KafkaRouter
    on_single: Callable[[PaymentRequested], Awaitable[None]]
    on_batch: Callable[[PaymentBatchRequested], Awaitable[None]]


def build_ingress_routes(publish_job: PublishJob) -> IngressRoutes:
    router = KafkaRouter()

    @router.subscriber(
        SINGLE_PAYMENTS_TOPIC,
        group_id=KAFKA_CONSUMER_GROUP,
        auto_offset_reset="earliest",
        ack_policy=AckPolicy.NACK_ON_ERROR,
        title="Single payment requested",
        description="Validates one payment and queues one normalized job.",
    )
    async def on_single(payment: PaymentRequested) -> None:
        await publish_job(normalize_single(payment))

    @router.subscriber(
        BATCH_PAYMENTS_TOPIC,
        group_id=KAFKA_CONSUMER_GROUP,
        auto_offset_reset="earliest",
        ack_policy=AckPolicy.NACK_ON_ERROR,
        title="Payment batch requested",
        description="Validates a business batch and queues its jobs in payload order.",
    )
    async def on_batch(batch: PaymentBatchRequested) -> None:
        for job in normalize_batch(batch):
            await publish_job(job)

    return IngressRoutes(router=router, on_single=on_single, on_batch=on_batch)
