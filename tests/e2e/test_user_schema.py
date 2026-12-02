import pytest
from framework.validators.response_validator import ResponseValidator
from framework.builders.request_builder import RequestBuilder

#Only THIS file needs it, Hence added here.Each test breaks exactly ONE thing in a copy of it.
VALID_USER = {
    "id": 1,
    "name": "vinay",
    "email": "vinay@tst.com",
    "gender": "female",
    "status": "active",
}

@pytest.mark.parametrize(
    "bad_user, expected_error",
    [
        pytest.param({**VALID_USER, "id": "123"}, "$.id: '123' is not of type 'integer'", id="id_as_string"),
        pytest.param({**VALID_USER, "gender": "other"}, "$.gender: 'other' is not one of", id="gender_not_in_enum"),
        pytest.param({**VALID_USER, "email": "not-an-email"}, "$.email: 'not-an-email' is not a 'email'", id="bad_email_format"),
        pytest.param({**VALID_USER, "extra": 1}, "'extra' was unexpected", id="unexpected_field"),
        pytest.param({"id": 1, "email": "nikky@company.com", "gender": "female", "status": "active"},
                     "'name' is a required property", id="missing_name"),
    ],
)
def test_user_schema_rejects_contract_drift(bad_user, expected_error):
    with pytest.raises(AssertionError) as error:
        ResponseValidator.validate_json_schema(bad_user, "user")
    assert expected_error in str(error.value)


def test_user_schema_accepts_valid_baseline():
    # proves the baseline is valid AND the validator doesn't reject everything;
    # without this, the negative tests could pass for the wrong reason
    ResponseValidator.validate_json_schema(VALID_USER, "user")

def test_get_users_list_matches_schema(api_client,create_user):
    userid = create_user["id"]
    print(userid)
    get_response = api_client.get(f"public/v2/users")
    ResponseValidator.validate_status_code(get_response, 200)
    ResponseValidator.validate_json_schema(get_response.json(), "users_list")

def test_get_single_user_matches_schema(api_client,create_user):
    userid = create_user["id"]
    get_response = api_client.get(f"public/v2/users/{userid}")
    ResponseValidator.validate_status_code(get_response, 200)
    ResponseValidator.validate_json_schema(get_response.json(), "user")

def test_invalid_create_returns_error_schema(api_client):
    payload = {"name": "", "email": "not-an-email", "gender": "other", "status": "active"}
    request_builder = RequestBuilder().build()
    post_response = api_client.post("public/v2/users", request_body=payload, **request_builder)
    ResponseValidator.validate_status_code(post_response, 422)
    ResponseValidator.validate_response_body_schema_gorestapi(post_response)

def test_create_user_response_matches_schema(api_client,test_data):
    payload = test_data()
    request_builder = RequestBuilder().build()
    post_response = api_client.post("public/v2/users", request_body=payload, **request_builder)
    ResponseValidator.validate_status_code(post_response, 201)
    ResponseValidator.validate_json_schema(post_response.json(), "user")
    post_response_json=post_response.json()
    user_id = post_response_json.get("id")
    delete_response = api_client.delete(f"public/v2/users/{user_id}")
    assert delete_response.status_code in (204, 404), (f"failed in teardown step , got {delete_response.status_code}")