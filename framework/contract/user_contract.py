from typing import Literal
from pydantic import BaseModel, ConfigDict


class UserContract(BaseModel):
    model_config = ConfigDict(extra="ignore",strict=True)

    id: int
    name: str
    email: str
    gender: Literal["male", "female"]
    status: Literal["active", "inactive"]