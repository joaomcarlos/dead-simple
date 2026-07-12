"""Input contract for editing an active contract."""

from collections.abc import Mapping
from typing import NotRequired, TypedDict

from app.routes.contracts.errors import InvalidContractInput
from app.routes.contracts.input._shared import (
    reject_unknown_fields,
    require_iso_date,
    require_non_empty_string,
    require_positive_integer,
)


class EditContractInput(TypedDict):
    title: NotRequired[str]
    value_cents: NotRequired[int]
    effective_on: NotRequired[str]


def parse_edit_contract(payload: Mapping[str, object]) -> EditContractInput:
    allowed = {"title", "value_cents", "effective_on"}
    reject_unknown_fields(payload, allowed)
    if not payload:
        raise InvalidContractInput(
            "Provide at least one of: title, value_cents, effective_on."
        )

    command = EditContractInput()
    if "title" in payload:
        command["title"] = require_non_empty_string(payload, "title")
    if "value_cents" in payload:
        command["value_cents"] = require_positive_integer(payload, "value_cents")
    if "effective_on" in payload:
        command["effective_on"] = require_iso_date(payload, "effective_on")
    return command
