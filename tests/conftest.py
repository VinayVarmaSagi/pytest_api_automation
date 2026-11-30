import pytest
import logging

from framework.builders.request_builder import RequestBuilder
from framework.auth.auth_manager import AuthManager
from framework.client.api_client import APIClient
from framework.utils.string_utils import generate_random_string,generate_random_email
from framework.config.config import BASE_URL
from framework.validators.response_validator import ResponseValidator

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

@pytest.fixture(scope="session")
def auth_token():
    auth = AuthManager()
    return auth.get_headers()

@pytest.fixture(scope="session")
def api_client(auth_token):
    client = APIClient(BASE_URL, headers=auth_token)
    yield client
    client.session.close()

@pytest.fixture(scope="function")
def make_client():
    clients = []

    def _make(token=None, token_ttl_seconds=120):
        auth = AuthManager(token, token_ttl_seconds)
        client = APIClient(BASE_URL, auth.get_headers())
        clients.append(client)
        return client

    yield _make

    for client in clients:
        client.session.close()

    return _make

@pytest.fixture()
def test_data():
    def _make(name=None, email=None, status="active", gender="male"):
        builder=RequestBuilder()
        builder.with_name(name if name is not None else generate_random_string(7))
        builder.with_email(email if email is not None else generate_random_email())
        builder.with_status(status)
        builder.with_gender(gender)
        return builder.get_payload()
    return _make

@pytest.fixture(autouse=True)
def log_test_boundaries(request):
    logging.info(f"===== STARTING: {request.node.name} =====")
    yield
    logging.info(f"===== FINISHED: {request.node.name} =====")

@pytest.fixture(scope="function")
def create_user(api_client,test_data):
    payload=test_data(gender="female")
    request_builder = RequestBuilder().build()
    post_response = api_client.post("public/v2/users", request_body=payload, **request_builder)
    user_id=None
    if post_response.status_code==201:
        post_response_json = post_response.json()
        user_id = post_response_json.get("id")
    try:
        ResponseValidator.validate_response_time(post_response)
        ResponseValidator.validate_status_code(post_response, 201)
        ResponseValidator.validate_request_header(post_response, "content-type", "application/json")
        yield post_response_json

    finally:
        if user_id:
            delete_response=api_client.delete(f"public/v2/users/{user_id}")
            assert delete_response.status_code in (204,404),(f"failed in teardown step , got {delete_response.status_code}")
            print(f"DELETED response code is {delete_response.status_code}")

def pytest_addoption(parser):
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help="also run tests marked as slow",
    )

def pytest_collection_modifyitems(config, items):
    for item in items:
        if item.path.name == "test_auth_manager.py":
            item.add_marker(pytest.mark.security)


    if config.getoption("--run-slow"):
        return  # flag given: leave everything as collected

    skip_slow = pytest.mark.skip(reason="slow test: pass --run-slow to run it")
    for item in items:
        if item.get_closest_marker("slow"):
            item.add_marker(skip_slow)