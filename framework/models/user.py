from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr


class User(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    id: int
    name: str
    email: EmailStr
    gender: Literal["male", "female"]
    status: Literal["active", "inactive"]