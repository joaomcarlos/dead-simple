"""Input contract for creating a contract."""

from collections.abc import Mapping
from typing import TypedDict

from app.routes.contracts.input._shared import (
    reject_unknown_fields,
    require_iso_date,
    require_non_empty_string,
    require_positive_integer,
)


class NewContractInput(TypedDict):
    customer_id: str
    title: str
    value_cents: int
    effective_on: str


def parse_new_contract(payload: Mapping[str, object]) -> NewContractInput:
    reject_unknown_fields(
        payload, {"customer_id", "title", "value_cents", "effective_on"}
    )
    return NewContractInput(
        customer_id=require_non_empty_string(payload, "customer_id"),
        title=require_non_empty_string(payload, "title"),
        value_cents=require_positive_integer(payload, "value_cents"),
        effective_on=require_iso_date(payload, "effective_on"),
    )
