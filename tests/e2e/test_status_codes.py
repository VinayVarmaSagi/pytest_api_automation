import pytest
from http import HTTPStatus
import time
from data.user_factory import UserFactory


@pytest.mark.parametrize("setup_status_code, target_status_code, is_duplicate_test", [
    # For a normal creation, there is no setup request (we can pass None)
    pytest.param(None, 201, False, id="created"), #usind id for differentiating in logs
    # For a duplicate test, the setup request MUST succeed (201), and the second must fail (422)
    pytest.param(201, 422, True, id="duplicate-email", marks=pytest.mark.negative),
])


@pytest.mark.regression
def test_status_codes_post_method(create_user,setup_status_code, target_status_code, is_duplicate_test, api_client):
    payload = UserFactory.default_user()

    if is_duplicate_test:
        first_response = api_client.post("public/v2/users", request_body=payload)
        assert first_response.status_code == setup_status_code

    response = api_client.post("public/v2/users", request_body=payload)
    assert response.status_code == target_status_code

@pytest.mark.regression
def test_create_user_returns_201(api_client):
    payload = UserFactory.default_user()
    response = api_client.post("public/v2/users", request_body=payload)
    user_id = response.json().get("id") if response.status_code == HTTPStatus.CREATED else None
    try:
        assert response.status_code == HTTPStatus.CREATED
    finally:
        if user_id:
            api_client.delete(f"public/v2/users/{user_id}")


@pytest.mark.regression
@pytest.mark.negative
def test_duplicate_email_returns_422(api_client, create_user):
    payload = {key: create_user[key] for key in ("name", "email", "gender", "status")}
    response = api_client.post("public/v2/users", request_body=payload)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


@pytest.mark.slow
def test_slow_example():
    time.sleep(3)