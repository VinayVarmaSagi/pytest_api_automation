# gorest API Test Automation Framework

A Python API test automation framework built against the public [gorest.co.in](https://gorest.co.in) REST API. It covers request building, auth, response validation (status codes, JSON Schema, Pydantic models), parameterized suites, and consumer contract testing.

## How to run

```bash
pip install -r requirements.txt
# add your gorest token to a .env file in PythonProject/
pytest
```

## Project layout

```
PythonProject/
├── pytest.ini                  # markers, test paths; run pytest from here
├── .env                        # gorest token (not committed)
├── framework/
│   ├── auth/
│   │   └── auth_manager.py     # loads the bearer token from .env
│   ├── builders/
│   │   └── request_builder.py  # Builder pattern: fluent headers/params/auth
│   ├── client/
│   │   └── api_client.py       # HTTP transport over requests, with logging
│   ├── contract/
│   │   ├── user_contract.py    # consumer contract (Pydantic)
│   │   └── export_schema.py    # writes the contract to framework/schemas/
│   ├── models/
│   │   └── user.py             # full gorest User response model
│   ├── schemas/
│   │   ├── user.json           # full-shape JSON Schema
│   │   └── user_v1.json        # generated consumer contract schema
│   ├── utils/
│   │   └── string_utils.py     # random names/emails for test data
│   └── validators/
│       └── response_validator.py
└── tests/
    ├── conftest.py             # api_client, test_data, create_user fixtures
    ├── test_user_contract.py   # live contract + schema checks
    ├── test_backward_compat.py # offline provider-change simulations
    └── ...                     # CRUD, status code, parameterized suites
```

## What this framework covers

- **A layered framework, not just tests.** The HTTP calls, request building, auth, validation and test data each live in their own module. The tests stay short and readable. If something about the API changes, I usually only have to fix it in one place.
- **A request builder.** Requests are put together with a fluent builder (headers, query params, auth), so a test reads almost like a sentence instead of a pile of dictionaries.
- **Token-based auth.** The bearer token is read from a `.env` file and never hardcoded or committed.
- **Full CRUD coverage on users.** Create, read, update and delete, including the cleanup. Fixtures create a fresh user for each test and delete it afterward, so tests don't leave junk behind or depend on each other.
- **Status codes and negative tests.** Beyond the happy path, I check the error cases too: missing or bad tokens, resources that don't exist, and validation errors (gorest's 422 responses), including what the error body looks like.
- **Response validation at two levels.** JSON Schema checks the overall shape of a response, and Pydantic models check the fields and types in Python. Between the two, a silent change in the API gets caught.
- **Parameterized suites.** Instead of copy-pasting the same test with different inputs, I use `pytest.mark.parametrize` to run one test across many inputs.
- **Dynamic test data.** Random names and emails are generated for every run, so tests don't collide on unique fields like email.
- **Pytest config, markers and hooks.** `pytest.ini` holds the markers and paths. Custom hooks add a `--run-slow` flag, skip slow tests by default and tag security tests automatically. There's also logging around every test, so failures are easier to trace.
- **Handling real-world API quirks.** Gorest is eventually consistent, so a GET right after a POST doesn't always see the new record yet. The tests account for that so they don't randomly fail.
- **Consumer contract testing.** I defined a consumer contract with only the fields my tests actually depend on, exported it as a versioned JSON Schema, and validate live responses against it. Separate offline tests simulate the provider changing things (dropping a field, renaming one, changing a type) to show which changes would break consumers and which wouldn't.
- **Parallel execution.** Tests run in parallel with `pytest-xdist`. I made them parallel-safe: no shared state, unique data per test, and each test cleans up after itself.
- **CI with GitHub Actions.** Smoke tests run on every push. Regression on PRs and a nightly run are next.

## What happens when you run `pytest`

0. **`requirements.txt`** is read only when you run `pip install -r requirements.txt` (one time, before any run). It's never loaded during a test run.
1. Pytest finds the root directory and reads **`pytest.ini`** (or `pyproject.toml`, `tox.ini`, `setup.cfg` if there's no `pytest.ini`). It picks up `addopts`, markers, `testpaths`, log settings and so on.
2. **Installed plugins load**, for example `pytest-html` or `pytest-xdist`.
3. **`conftest.py` is imported.** This one step pulls in a lot:
   - Its imports load the framework modules: `config.py`, `auth_manager.py`, `api_client.py`, `request_builder.py`, `response_validator.py`, `string_utils.py`.
   - `config.py` runs `load_dotenv()`, so `.env` gets read here.
   - `logging.basicConfig(...)` runs.
   - Fixtures and hooks get registered, but not run yet.
   - Any `__init__.py` files run as their packages get imported.
4. **`pytest_addoption`** registers `--run-slow`. Then the command line is parsed: `addopts` from `pytest.ini` plus whatever you typed.
5. **Collection.** Pytest walks `testpaths`, imports any nested `conftest.py` files, then imports each `test_*.py` file and finds the test functions.
6. **`pytest_collection_modifyitems`** adds the security markers and skips slow tests.
7. **Tests run.** For each test:
   - Fixtures are set up. Session-scoped ones (`auth_token`, `api_client`) are created only on first need.
   - The autouse fixture (`log_test_boundaries`) starts.
   - The test body runs.
   - Function-scoped teardown runs (`create_user` deletes its user).
8. **End of session.** Session teardown runs (`api_client` closes its session), then pytest prints the summary.

**Worth knowing**
- Files that never load during a test run: `requirements.txt`, `.gitignore` and `README.md`.
- `config.py` doesn't load because pytest knows about it. It loads only because `conftest.py` (or a test file) imports it. If nothing imported it, it would never run.