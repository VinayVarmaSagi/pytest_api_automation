import pytest
import json
from framework.builders.request_builder import RequestBuilder
from framework.validators.response_validator import ResponseValidator

@pytest.fixture
def create_user(api_client,test_data):
    payload=test_data(gender="female")
    request=RequestBuilder().build()
    post_response = api_client.post("public/v2/users", request_body=payload,**request)
    ResponseValidator.validate_response_time(post_response)
    ResponseValidator.validate_status_code(post_response, 201)
    post_response_json = post_response.json()
    print(post_response_json)

    post_request_body=json.loads(post_response.request.body)
    assert post_request_body.get("name") == post_response_json.get("name")
    return post_response_json.get("id")

@pytest.mark.smoke
@pytest.mark.regression
def test_get_request_headers_validation(create_user,api_client):
    user_id = create_user
    get_response = api_client.get(f"public/v2/users/{user_id}")
    get_response_json = get_response.json()
    print(get_response_json)
    ResponseValidator.validate_response_time(get_response)
    ResponseValidator.validate_status_code(get_response,200)
    ResponseValidator.validate_request_header(get_response,"Authorization","Bearer")
    ResponseValidator.validate_response_header(get_response,"content-type","application/json")