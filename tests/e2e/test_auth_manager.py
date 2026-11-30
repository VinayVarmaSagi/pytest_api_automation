import time
import pytest

from framework.auth.auth_manager import AuthManager
from framework.client.api_client import APIClient
from framework.builders.request_builder import RequestBuilder
from framework.validators.response_validator import ResponseValidator
from framework.config.config import TOKEN

@pytest.mark.smoke
def test_positive_auth(test_data):
    auth = AuthManager()
    client = APIClient("https://gorest.co.in/", headers=auth.get_headers())
    payload=test_data(gender="female")
    request_builder = RequestBuilder().build()
    post_response = client.post("public/v2/users", request_body=payload,**request_builder)
    ResponseValidator.validate_response_time(post_response)
    ResponseValidator.validate_status_category(post_response, '2XX')
    ResponseValidator.validate_status_code(post_response,201)
    post_response_json = post_response.json()
    print(post_response_json)
    return post_response_json.get("id")

@pytest.mark.slow
@pytest.mark.regression
@pytest.mark.security
@pytest.mark.negative
def test_negative_auth_manager_refresh_logic():
    auth = AuthManager(token="invalid",token_ttl_seconds=1)
    assert auth.is_token_expired()==False
    time.sleep(1.5)
    assert auth.is_token_expired() == True
    old_issued_at=auth._token_issued_at
    auth.get_valid_token()
    new_issued_at=auth._token_issued_at
    assert new_issued_at>old_issued_at
    assert auth.is_token_expired() == False

@pytest.mark.regression
@pytest.mark.security
@pytest.mark.negative
def test_negative_auth_invalid_token_rejected(make_client,test_data):
    client = make_client(token="invalid")
    payload=test_data(gender="female")
    request_builder = RequestBuilder().build()
    post_response = client.post("public/v2/users", request_body=payload,**request_builder)
    ResponseValidator.validate_response_time(post_response)
    ResponseValidator.validate_status_code(post_response,401)
    post_response_json = post_response.json()
    ResponseValidator.validate_response_field_value(post_response_json,"message","Invalid token")
    print("response json is",post_response_json)

@pytest.mark.security
@pytest.mark.negative
@pytest.mark.skipif(not TOKEN, reason="TOKEN env var not set: needs a valid token for the initial 201 call")
def test_negative_auth_token_corrupted_mid_suite(make_client, test_data):
    auth = AuthManager()
    client = make_client()

    payload=test_data(gender="female")
    request = RequestBuilder().build()
    request.pop("auth", None)

    good_response = client.post("public/v2/users", request_body=payload,
                                auth=auth._token, **request)
    ResponseValidator.validate_response_time(good_response)
    ResponseValidator.validate_status_code(good_response,201)


    auth._token = "corrupted"
    assert auth.is_token_expired() == False

    bad_response = client.post("public/v2/users", request_body=payload,
                               auth=auth._token, **request)
    ResponseValidator.validate_response_time(bad_response)
    ResponseValidator.validate_status_code(bad_response, 401)
    post_response_json = bad_response.json()
    ResponseValidator.validate_response_field_value(post_response_json, "message", "Invalid token")