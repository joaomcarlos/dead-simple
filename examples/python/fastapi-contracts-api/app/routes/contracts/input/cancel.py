from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class CancelContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=240)
    ]
