import copy

import pytest

from framework.contract.user_contract import UserContract
from framework.validators.response_validator import ResponseValidator
from pydantic import ValidationError


BASELINE_USER = {
    "id": 8640717,
    "name": "Asha Rao",
    "email": "asha.rao@example.com",
    "gender": "female",
    "status": "active",
}


def add_field(payload):
    payload["phone"] = "555-1234"


def remove_email(payload):
    del payload["email"]


def id_to_non_numeric_string(payload):
    payload["id"] = "usr_8640717"


def id_to_numeric_string(payload):
    payload["id"] = "8640717"


def status_new_enum_value(payload):
    payload["status"] = "suspended"


def name_to_null(payload):
    payload["name"] = None


# (provider change, should the contract still pass?)
CASES = [
    pytest.param(add_field, True, id="new_field_added"),
    pytest.param(remove_email, False, id="required_field_removed"),
    pytest.param(id_to_non_numeric_string, False, id="id_type_changed"),
    pytest.param(id_to_numeric_string, False, id="id_numeric_string_coerced"),
    pytest.param(status_new_enum_value, False, id="status_enum_expanded"),
    pytest.param(name_to_null, False, id="required_field_nullable"),
]


@pytest.mark.contract
def test_baseline_payload_honors_contract():
    ResponseValidator.validate_contract(BASELINE_USER, UserContract)


@pytest.mark.contract
@pytest.mark.parametrize("provider_change, should_pass", CASES)
def test_backward_compatibility(provider_change, should_pass):
    payload = copy.deepcopy(BASELINE_USER)
    provider_change(payload)

    if should_pass:
        ResponseValidator.validate_contract(payload, UserContract)
    else:
        with pytest.raises(ValidationError):
            ResponseValidator.validate_contract(payload, UserContract)