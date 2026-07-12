from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from faststream import AckPolicy
from faststream.rabbit import RabbitRouter

from app.payments.processing.input.job import PaymentJob
from app.payments.processing.logic.gateway import PaymentGateway
from app.payments.processing.logic.process import Clock, process_payment
from app.payments.processing.output.result import PaymentProcessed

PAYMENT_JOBS_QUEUE = "payments.jobs.v1"
PAYMENT_RESULTS_QUEUE = "payments.processed.v1"


@dataclass(frozen=True)
class ProcessingRoutes:
    router: RabbitRouter
    result_publisher: Any
    on_job: Callable[[PaymentJob], Awaitable[PaymentProcessed]]


def build_processing_routes(*, gateway: PaymentGateway, clock: Clock) -> ProcessingRoutes:
    router = RabbitRouter()
    result_publisher = router.publisher(
        PAYMENT_RESULTS_QUEUE,
        persist=True,
        title="Payment processed",
        description="Emits the deterministic result of one payment job.",
    )

    @result_publisher
    @router.subscriber(
        PAYMENT_JOBS_QUEUE,
        ack_policy=AckPolicy.NACK_ON_ERROR,
        title="Process payment job",
        description="Consumes one normalized payment job from the internal work queue.",
    )
    async def on_job(job: PaymentJob) -> PaymentProcessed:
        return await process_payment(job, gateway=gateway, clock=clock)

    return ProcessingRoutes(
        router=router,
        result_publisher=result_publisher,
        on_job=on_job,
    )
