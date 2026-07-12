from datetime import UTC, datetime
from typing import Protocol, cast
from unittest.mock import Mock
from uuid import UUID

import pytest
from faststream.kafka import TestKafkaBroker
from faststream.rabbit import TestRabbitBroker

from app.payments.ingress.input.batch import PaymentBatchRequested
from app.payments.ingress.input.single import PaymentRequested
from app.payments.ingress.routing import BATCH_PAYMENTS_TOPIC, SINGLE_PAYMENTS_TOPIC
from app.payments.processing.input.job import PaymentJob
from app.payments.processing.logic.gateway import Authorization
from app.routing import create_application


class RecordingGateway:
    def __init__(self) -> None:
        self.payment_ids: list[str] = []

    async def authorize(self, job: PaymentJob) -> Authorization:
        payment_id = str(job.payment_id)
        self.payment_ids.append(payment_id)
        return Authorization(status="approved", provider_reference="recording_ref")


class MockedPublisher(Protocol):
    mock: Mock


def test_asyncapi_exposes_job_contract_without_credentials() -> None:
    bundle = create_application()

    schema = bundle.app.schema.to_specification().to_jsonable()
    job_payload = schema["components"]["messages"]["Normalized payment job:Message"]["payload"]
    server_hosts = [server["host"] for server in schema["servers"].values()]

    assert job_payload == {"$ref": "#/components/schemas/PaymentJob"}
    assert all("guest" not in host for host in server_hosts)
    assert bundle.app.brokers == [bundle.rabbit_broker, bundle.kafka_broker]


async def test_shutdown_stops_ingress_before_sink(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bundle = create_application()
    stopped: list[str] = []

    async def stop_kafka() -> None:
        stopped.append("kafka")

    async def stop_rabbit() -> None:
        stopped.append("rabbit")

    monkeypatch.setattr(bundle.kafka_broker, "stop", stop_kafka)
    monkeypatch.setattr(bundle.rabbit_broker, "stop", stop_rabbit)

    await bundle.app.stop()

    assert stopped == ["kafka", "rabbit", "kafka"]


async def test_single_payment_flows_kafka_to_rabbit_without_live_brokers(
    payment: PaymentRequested,
) -> None:
    gateway = RecordingGateway()
    bundle = create_application(
        gateway=gateway,
        clock=lambda: datetime(2026, 7, 13, 9, 31, tzinfo=UTC),
    )

    async with (
        TestRabbitBroker(bundle.rabbit_broker),
        TestKafkaBroker(
            bundle.kafka_broker,
        ) as kafka,
    ):
        await kafka.publish(payment.model_dump(mode="json"), topic=SINGLE_PAYMENTS_TOPIC)

        assert gateway.payment_ids == [str(payment.payment_id)]
        result_publisher = cast(MockedPublisher, bundle.processing_routes.result_publisher)
        result_publisher.mock.assert_called_once()


async def test_business_batch_queues_each_payment_without_live_brokers(
    payment: PaymentRequested,
) -> None:
    second_payment = payment.model_copy(
        update={"payment_id": UUID("0c665e31-45fc-4c94-95b1-a121d49449ba")},
    )
    batch = PaymentBatchRequested(
        batch_id=UUID("cb7eeec9-93f4-4f6b-b962-a65504d5d71c"),
        payments=(payment, second_payment),
        requested_at=payment.requested_at,
    )
    gateway = RecordingGateway()
    bundle = create_application(
        gateway=gateway,
        clock=lambda: datetime(2026, 7, 13, 9, 31, tzinfo=UTC),
    )

    async with (
        TestRabbitBroker(bundle.rabbit_broker),
        TestKafkaBroker(
            bundle.kafka_broker,
        ) as kafka,
    ):
        await kafka.publish(batch.model_dump(mode="json"), topic=BATCH_PAYMENTS_TOPIC)

        assert gateway.payment_ids == [str(payment.payment_id), str(second_payment.payment_id)]
        result_publisher = cast(MockedPublisher, bundle.processing_routes.result_publisher)
        assert result_publisher.mock.call_count == 2
