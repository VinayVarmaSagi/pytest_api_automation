"""
Consumer contract for the gorest User resource.

Why this lives separately from models/user.py:
- models/user.py describes the FULL response gorest sends back.
- This contract describes only what OUR tests (the consumer) actually depend on.
  If gorest adds, renames or drops a field we never read, this contract
  should not care. If it changes a field we DO read, this contract must fail.
Keeping the two apart is what lets the provider evolve freely without
breaking us, and tells us exactly what "breaking" means for our side.
"""

from typing import Literal
#Literal restricts field to exact values

from pydantic import BaseModel, ConfigDict
#BaseModel is the class all pydantic models inherit from


class UserContract(BaseModel):
    #inherting from BaseModel gives everything for this class - type checking and type conversion which tests methods use while calling this class

    # Extra fields: "ignore" (tolerant reader).
    # A provider adding a new field (e.g. "phone") is a backward-compatible
    # change, so it must NOT fail our contract. "forbid" would turn every
    # additive change on gorest's side into a false alarm for us.
    # Trade-off: we won't notice new fields, which is fine because we don't use them.
    model_config = ConfigDict(extra="ignore")
    #Pydantic v2 looks for a class attribute named exactly model_config. extra decides what happens to fields that the model doesn’t declare:
    #"ignore" is already Pydantic’s default, so technically this line changes nothing. It’s there to make the decision visible: anyone reading the contract sees that accepting new provider fields was a deliberate choice.

    id: int
    name: str
    email: str
    gender: Literal["male", "female"]
    status: Literal["active", "inactive"]