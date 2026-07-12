"""Public boundary of the RabbitMQ-facing payment processing black box."""

from app.payments.processing.logic.gateway import DeterministicGateway, PaymentGateway
from app.payments.processing.logic.process import Clock, utc_now
from app.payments.processing.routing import (
    PAYMENT_JOBS_QUEUE,
    PAYMENT_RESULTS_QUEUE,
    ProcessingRoutes,
    build_processing_routes,
)

__all__ = [
    "PAYMENT_JOBS_QUEUE",
    "PAYMENT_RESULTS_QUEUE",
    "Clock",
    "DeterministicGateway",
    "PaymentGateway",
    "ProcessingRoutes",
    "build_processing_routes",
    "utc_now",
]
