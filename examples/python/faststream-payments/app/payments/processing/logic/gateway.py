from dataclasses import dataclass
from hashlib import sha256
from typing import Literal, Protocol

from app.payments.processing.input.job import PaymentJob


@dataclass(frozen=True)
class Authorization:
    status: Literal["approved", "declined"]
    provider_reference: str


class PaymentGateway(Protocol):
    async def authorize(self, job: PaymentJob) -> Authorization:
        """Authorize one normalized job or raise an infrastructure error."""


class DeterministicGateway:
    """Local demo gateway with predictable output and no network calls.

    Tokens ending in ``_decline`` are declined. All other tokens are approved.
    The provider reference is stable for a job, which makes tests and retries
    deterministic. Replace this adapter in a production application.
    """

    async def authorize(self, job: PaymentJob) -> Authorization:
        status: Literal["approved", "declined"]
        status = "declined" if job.payment_method_token.endswith("_decline") else "approved"
        digest = sha256(str(job.job_id).encode()).hexdigest()[:16]
        return Authorization(status=status, provider_reference=f"demo_{digest}")
