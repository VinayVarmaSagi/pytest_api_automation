from http import HTTPStatus

import pytest
from framework.builders.request_builder import RequestBuilder
from framework.validators.response_validator import ResponseValidator

def test_get_is_idempotent(api_client,create_user):
    user_id = create_user.get("id")
    get_response_1=api_client.get(f"public/v2/users/{user_id}")
    get_response_json_1=get_response_1.json()
    print(get_response_json_1)
    ResponseValidator.validate_response_time(get_response_1)
    ResponseValidator.validate_status_code(get_response_1,200)

    get_response_2 = api_client.get(f"public/v2/users/{user_id}")
    get_response_json_2 = get_response_2.json()
    print(get_response_json_2)
    ResponseValidator.validate_response_time(get_response_2)
    ResponseValidator.validate_status_code(get_response_1,200)
    assert get_response_json_1==get_response_json_2

def test_put_is_idempotent(api_client,test_data,create_user):
    user_id = create_user.get("id")
    payload=test_data(name="vin va",status="inactive")
    request = RequestBuilder().build()
    put_response_1=api_client.put(f"public/v2/users/{user_id}",request_body=payload,**request)
    ResponseValidator.validate_response_time(put_response_1)
    ResponseValidator.validate_status_code(put_response_1,200)
    put_response_json_1 = put_response_1.json()
    print(put_response_json_1)
    ResponseValidator.validate_response_field_value(put_response_json_1,"status","inactive")
    ResponseValidator.validate_response_field_value(put_response_json_1,"name","vin va")


    put_response_2=api_client.put(f"public/v2/users/{user_id}",request_body=payload,**request)
    ResponseValidator.validate_response_time(put_response_2)
    ResponseValidator.validate_status_code(put_response_2, 200)
    put_response_json_2 = put_response_2.json()
    print(put_response_json_2)
    ResponseValidator.validate_response_field_value(put_response_json_2, "status", "inactive")
    ResponseValidator.validate_response_field_value(put_response_json_2, "name", "vin va")


@pytest.mark.regression
def test_post_is_idempotent(api_client,test_data):
    request=RequestBuilder().build()
    payload=test_data(gender="female",status="active")
    post_response1 = api_client.post("public/v2/users", request_body=payload,**request)
    ResponseValidator.validate_response_time(post_response1)
    ResponseValidator.validate_status_code(post_response1, 201)

    post_response_json1 = post_response1.json()
    print(post_response_json1)


    post_response2 = api_client.post("public/v2/users", request_body=payload,**request)
    ResponseValidator.validate_response_time(post_response2)
    ResponseValidator.validate_status_code(post_response2, 422)
    post_response_json2 = post_response2.json()
    print(post_response_json2)
    assert post_response_json1!=post_response_json2

@pytest.mark.regression
@pytest.mark.xfail(
    reason="KNOWN-BUG <ticket-id>: GET /users/1234 expected 200, API returns 404",
    raises=AssertionError,
    strict=True
)
def test_xfail_because_of_bug(api_client):
    response = api_client.get("public/v2/users/1234")
    ResponseValidator.validate_status_code(response, HTTPStatus.OK)