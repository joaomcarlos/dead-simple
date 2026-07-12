"""Input contract for cancelling an active contract."""

from collections.abc import Mapping
from typing import TypedDict

from app.routes.contracts.input._shared import (
    reject_unknown_fields,
    require_non_empty_string,
)


class CancelContractInput(TypedDict):
    reason: str


def parse_cancel_contract(payload: Mapping[str, object]) -> CancelContractInput:
    reject_unknown_fields(payload, {"reason"})
    return CancelContractInput(reason=require_non_empty_string(payload, "reason"))
