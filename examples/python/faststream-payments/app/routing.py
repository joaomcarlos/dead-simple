from dataclasses import dataclass

from faststream import FastStream
from faststream.kafka import KafkaBroker
from faststream.rabbit import RabbitBroker, RabbitQueue

from app.payments.ingress import IngressRoutes, PaymentJob, build_ingress_routes
from app.payments.processing import (
    PAYMENT_JOBS_QUEUE,
    PAYMENT_RESULTS_QUEUE,
    Clock,
    DeterministicGateway,
    PaymentGateway,
    ProcessingRoutes,
    build_processing_routes,
    utc_now,
)
from app.settings import Settings


@dataclass(frozen=True)
class ApplicationBundle:
    """App wiring and test seams; leaf modules never construct infrastructure."""

    app: FastStream
    kafka_broker: KafkaBroker
    rabbit_broker: RabbitBroker
    ingress_routes: IngressRoutes
    processing_routes: ProcessingRoutes


def create_application(
    settings: Settings | None = None,
    *,
    gateway: PaymentGateway | None = None,
    clock: Clock = utc_now,
) -> ApplicationBundle:
    settings = settings or Settings()
    gateway = gateway or DeterministicGateway()

    kafka_broker = KafkaBroker(settings.kafka_url)
    rabbit_broker = RabbitBroker(
        settings.rabbit_url,
        specification_url=settings.rabbit_specification_url,
    )

    job_publisher = rabbit_broker.publisher(
        PAYMENT_JOBS_QUEUE,
        persist=True,
        schema=PaymentJob,
        title="Normalized payment job",
        description="Internal work item produced from either Kafka payload shape.",
    )
    ingress_routes = build_ingress_routes(job_publisher.publish)
    processing_routes = build_processing_routes(gateway=gateway, clock=clock)

    kafka_broker.include_router(ingress_routes.router)
    rabbit_broker.include_router(processing_routes.router)

    # Start the internal sink before Kafka ingress can deliver source events.
    app = FastStream(rabbit_broker, kafka_broker)

    @app.on_startup
    async def declare_result_queue() -> None:
        # Connect and declare before Rabbit subscribers can consume a backlog.
        # RabbitBroker.start() reuses this connection when FastStream starts it.
        await rabbit_broker.connect()
        await rabbit_broker.declare_queue(
            RabbitQueue(PAYMENT_RESULTS_QUEUE, durable=True),
        )

    @app.on_shutdown
    async def stop_ingress_before_sink() -> None:
        # Application.stop() otherwise follows startup order. Stop the source
        # first so it cannot accept work while the internal sink is stopping.
        await kafka_broker.stop()

    return ApplicationBundle(
        app=app,
        kafka_broker=kafka_broker,
        rabbit_broker=rabbit_broker,
        ingress_routes=ingress_routes,
        processing_routes=processing_routes,
    )
