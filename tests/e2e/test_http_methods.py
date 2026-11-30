import pytest
from framework.builders.request_builder import RequestBuilder
from framework.validators.response_validator import ResponseValidator

@pytest.fixture
def create_user(api_client,test_data):
    payload=test_data(gender="female")
    request=RequestBuilder().build()
    post_response = api_client.post("public/v2/users", request_body=payload,**request)
    ResponseValidator.validate_response_time(post_response)
    ResponseValidator.validate_status_code(post_response,201)
    ResponseValidator.validate_status_category(post_response, '2XX')
    post_response_json = post_response.json()
    print(post_response_json)
    return post_response_json.get("id")

@pytest.mark.smoke
@pytest.mark.regression
def test_get_user(create_user,api_client,test_data):
    user_id=create_user
    get_response=api_client.get(f"public/v2/users/{user_id}")
    ResponseValidator.validate_response_time(get_response)
    ResponseValidator.validate_status_code(get_response,200)
    ResponseValidator.validate_status_category(get_response, '2XX')
    get_response_json=get_response.json()
    print(get_response_json)
    assert get_response_json["id"] == user_id

@pytest.mark.smoke
@pytest.mark.regression
def test_delete_user(create_user,api_client):
    user_id=create_user
    delete_response=api_client.delete(f"public/v2/users/{user_id}")
    ResponseValidator.validate_response_time(delete_response)
    ResponseValidator.validate_status_code(delete_response, 204)
    ResponseValidator.validate_status_category(delete_response, '2XX')