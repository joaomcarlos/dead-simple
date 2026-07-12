from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from pydantic.json_schema import SkipJsonSchema


class EditContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
        ]
        | SkipJsonSchema[None]
    ) = None
    value_cents: int | SkipJsonSchema[None] = Field(
        default=None,
        ge=0,
        le=1_000_000_000,
    )
    currency: (
        Annotated[
            str,
            StringConstraints(
                strip_whitespace=True,
                to_upper=True,
                pattern=r"^[A-Za-z]{3}$",
            ),
        ]
        | SkipJsonSchema[None]
    ) = None
    external_reference: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)
        ]
        | SkipJsonSchema[None]
    ) = None

    @model_validator(mode="after")
    def require_at_least_one_change(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("At least one editable field is required")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Editable fields cannot be null")
        return self
