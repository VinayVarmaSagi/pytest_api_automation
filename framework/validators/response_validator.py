from framework.config.config import MAX_RESPONSE_TIMEOUT
import json
from pathlib import Path
from functools import lru_cache
from jsonschema import Draft7Validator,FormatChecker
from referencing import Registry, Resource
from typing import Type
from pydantic import BaseModel, ValidationError

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"
class ResponseValidator:

    @staticmethod
    def validate_response_time(response,max_ms=MAX_RESPONSE_TIMEOUT):
        elapsed_ms=response.elapsed.total_seconds()*1000
        assert elapsed_ms<=max_ms,(f'response time expected should be less than {max_ms} but the current response time is {elapsed_ms}')

    @staticmethod
    def validate_status_code(response, expected_status_code):
        assert response.status_code==expected_status_code,(f"expected status code {expected_status_code} but got {response.status_code}")

    @staticmethod
    def validate_request_header(response,expectedkey,expectedvalue):
        assert response.request.headers[expectedkey].startswith(expectedvalue),(f"expected header value as {expectedvalue} but got {response.request.headers[expectedkey]}")

    @staticmethod
    def validate_response_header(response, expectedkey, expectedvalue):
        assert response.headers[expectedkey].startswith(expectedvalue), (
            f"expected response value as {expectedvalue} but got {response.headers[expectedkey]}")

    @staticmethod
    def validate_status_category(response,expected_category):
        response_status_code=response.status_code
        validate_code=f'{str(response_status_code)[0]}XX'
        valid_status_codes = ['2XX', '3XX', '4XX', '5XX']
        if expected_category not in valid_status_codes:
            raise ValueError(f'Invalid expected category target requested : {valid_status_codes}')

        assert expected_category == validate_code,(f"API Status Code mismatch! Got {response_status_code} ({validate_code}), "
            f"but expected category {expected_category}.")

    @staticmethod
    def validate_response_body_schema_gorestapi(response):
        ResponseValidator.validate_json_schema(response.json(), "error")


    @staticmethod
    def validate_schema(response,model):
        try:
            return model(**response)
        except Exception as e:
            raise AssertionError(f'schema validation failed:{e}')

    @staticmethod
    def validate_response_field_value(response,field_path_or_name,expected):
        dotmatch="." in field_path_or_name
        if not dotmatch:
            actual = response.get(field_path_or_name)
            assert actual == expected, (
                f"expected '{field_path_or_name}' = {expected!r}, got {actual!r}"
            )
        else:
            """field_path like 'user.address.city' for nested lookups."""
            keys=field_path_or_name.split(".")#splits into array
            current=response
            for key in keys:
                assert isinstance(current,dict) and key in current,(f"missing field {key} in path {field_path_or_name}")
                current=current[key]
            assert current == expected, (
                    f"expected '{field_path_or_name}' = {expected!r}, got {current!r}"
            )


    @staticmethod
    @lru_cache(maxsize=None)
    def _load_schema(schema_name):
       with open(SCHEMA_DIR / f"{schema_name}.json") as f:
            return json.load(f)


    @staticmethod
    @lru_cache(maxsize=None)
    def _schema_registry():
        resources = [
            (path.name, Resource.from_contents(json.loads(path.read_text())))
            for path in SCHEMA_DIR.glob("*.json")
        ]
        return Registry().with_resources(resources)

    @staticmethod
    def validate_json_schema(response_json, schema_name):
        schema = ResponseValidator._load_schema(schema_name)
        Draft7Validator.check_schema(
            schema)
        validator = Draft7Validator(
            schema,
            registry=ResponseValidator._schema_registry(),
            format_checker=FormatChecker(),
        )
        errors = sorted(validator.iter_errors(response_json), key=lambda e: e.json_path)
        assert not errors, (
                f"Schema '{schema_name}' validation failed with {len(errors)} error(s):\n"
                + "\n".join(f"  {e.json_path}: {e.message}" for e in errors)
        )

    @staticmethod
    def validate_contract(data, contract: Type[BaseModel]):
        items = data if isinstance(data, list) else [data]

        for index, item in enumerate(items):
            try:
                contract.model_validate(item)
            except ValidationError as e:

               raise AssertionError(
                    f"Contract violation at item {index} (id={item.get('id')}):\n{e}"
                ) from None