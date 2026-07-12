"""Public representation of one contract."""

from typing import Literal, TypedDict

from app.routes.contracts.storage import ContractRecord


class ContractOutput(TypedDict):
    id: str
    customer_id: str
    title: str
    value_cents: int
    effective_on: str
    status: Literal["active", "cancelled"]
    cancellation_reason: str | None
    revision: int


def contract_output(record: ContractRecord) -> ContractOutput:
    return ContractOutput(
        id=record["id"],
        customer_id=record["customer_id"],
        title=record["title"],
        value_cents=record["value_cents"],
        effective_on=record["effective_on"],
        status=record["status"],
        cancellation_reason=record["cancellation_reason"],
        revision=record["revision"],
    )
