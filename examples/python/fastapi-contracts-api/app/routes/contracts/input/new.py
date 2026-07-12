from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class NewContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_id: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)
    ]
    title: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
    ]
    value_cents: int = Field(ge=0, le=1_000_000_000)
    currency: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            to_upper=True,
            pattern=r"^[A-Za-z]{3}$",
        ),
    ] = "EUR"
    external_reference: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)
        ]
        | None
    ) = None
