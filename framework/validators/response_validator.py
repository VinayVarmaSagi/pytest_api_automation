import re
from framework.config.config import MAX_RESPONSE_TIMEOUT
import json
from pathlib import Path
from functools import lru_cache
from jsonschema import Draft7Validator,FormatChecker
from referencing import Registry, Resource
from typing import Type
from pydantic import BaseModel, ValidationError

#this loads once per session
SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"
class ResponseValidator:

    @staticmethod
    def validate_response_time(response,max_ms=MAX_RESPONSE_TIMEOUT):
        elapsed_ms=response.elapsed.total_seconds()*1000 #to convert secs into ms
        assert elapsed_ms<=max_ms,(f'response time expected should be less than {max_ms} but the current response time is {elapsed_ms}')

    @staticmethod
    def validate_status_code(response, expected_status_code):
        assert response.status_code==expected_status_code,(f"expected status code {expected_status_code} but got {response.status_code}")
        #above are assertion msgs, expected vs actual msgs something like AssertionError: Expected status code 201, but got 400
        #static method - since it belongs to class and we can access using classname. and it doesnt have self , similarly we have instance methods and class methods which we will learn later

    @staticmethod
    def validate_request_header(response,expectedkey,expectedvalue):
        assert response.request.headers[expectedkey].startswith(expectedvalue),(f"expected header value as {expectedvalue} but got {response.request.headers[expectedkey]}")

    @staticmethod
    def validate_response_header(response, expectedkey, expectedvalue):
        assert response.headers[expectedkey].startswith(expectedvalue), (
            f"expected response value as {expectedvalue} but got {response.headers[expectedkey]}")

    @staticmethod
    def validate_status_category(response,expected_category):
        response_status_code=response.status_code#status code is int and it doesnt have [0] so convert to str first as shown below
        validate_code=f'{str(response_status_code)[0]}XX' #taking first index and making it like 2XX, 4XX etc
        valid_status_codes = ['2XX', '3XX', '4XX', '5XX']
        if expected_category not in valid_status_codes:
            raise ValueError(f'Invalid expected category target requested : {valid_status_codes}')

        assert expected_category == validate_code,(f"API Status Code mismatch! Got {response_status_code} ({validate_code}), "
            f"but expected category {expected_category}.")#using string concatenation f" {value} , "f" {other valuie} for us"

    @staticmethod
    def validate_response_body_schema_gorestapi(response):
        # replaced ~20 lines of manual loops with the error.json contract
        ResponseValidator.validate_json_schema(response.json(), "error")

    """
    All the below is equivalent to above
    @staticmethod
    def validate_response_body_schema_gorestapi(response):
        expected_response_json_keys = ["field","message"]
        response_json=response.json()

        #checks response json is a list
        assert isinstance(response_json,list),(f"expected the response json as list but got {type(response_json).__name__}")#.__name__ prints just list,dict etc instead of class <'dict'> to keep msgs clear in logs


        #enumerate() gives you both the index and the value while looping — so you don't have to manually track a counter.
        for index,item in enumerate(response_json):#index , item is the dictionary for our 422 go rest response
            assert isinstance(item,dict),(f"expected {item} as dictionary but got {type(item).__name__}")#using "" instead of single because of something like '' comes in between it doesnt throw syntax errors

            #here compare every key of expected key with the actual key instead of comparing every actual key present in expected key
            for expectedkey in expected_response_json_keys:
                assert expectedkey in item,(f"expected the keys from list of {expected_response_json_keys} but {expectedkey} key is missing in response json ")
        
        422 response -
                [
          {
            "field": "email",
            "message": "has already been taken"
          }
        ]
        """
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
        #if the response is simple and doesnt have any field path with dot like user.msg, then we are trying to fetch the value using            #return None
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
            #return current

    @staticmethod
    @lru_cache(maxsize=None)  # order matters: @staticmethod must be on top on Python 3.9
    #Decorators apply bottom-up. So lru_cache wraps the plain function first, then staticmethod wraps the cached version.
    #lru cache reads file and returns the stored dict
    def _load_schema(schema_name):
        # cached -> each schema file is read from disk once per test session
        # the same dict is returned every call, so never mutate the returned schema
        #Every caller gets the same dict object from the cache. If one test did schema["required"].remove("email"), every later test would use the damaged schema for the rest of the session.
        with open(SCHEMA_DIR / f"{schema_name}.json") as f:
            return json.load(f)
        #This builds the path schemas/user.json and opens it. with makes sure the file is closed even if an error happens. json.load(f) parses the file into a dict.


    @staticmethod
    @lru_cache(maxsize=None)
    def _schema_registry():
        # lookup table of every schema in schemas/, keyed by file name ("user.json" -> its schema)
        # lets one schema point to another via "$ref": "user.json"; built once per session
        resources = [
            (path.name, Resource.from_contents(json.loads(path.read_text())))
            for path in SCHEMA_DIR.glob("*.json")
        ]
        #SCHEMA_DIR.glob("*.json") finds every .json file in schemas/.
        #path.read_text() reads it, and json.loads(...) turns it into a dict. (loads takes a string. load takes an open file.)
        #Resource.from_contents(...) wraps the dict as a resource the referencing library understands. This is the line that reads $schema and raised CannotDetermineSpecification when user_v1.json was in the folder.
        #(path.name, ...) pairs each resource with its filename, like ("user.json", <Resource>).
        return Registry().with_resources(resources)
        #This builds the lookup table. If a schema contains "$ref": "user.json", the validator resolves that filename to the right schema through this registry.

    @staticmethod
    def validate_json_schema(response_json, schema_name):
        # schema check against schemas/<schema_name>.json (Pydantic check stays in validate_schema)
        schema = ResponseValidator._load_schema(schema_name)
        Draft7Validator.check_schema(
            schema)  # SchemaError if the schema FILE is broken (validate() did this for us; Draft7Validator doesn't)
        validator = Draft7Validator(
            schema,
            registry=ResponseValidator._schema_registry(),  # resolves $ref to other schema files
            format_checker=FormatChecker(),
        ) # without format_checker, "format": "email" is ignored
        errors = sorted(validator.iter_errors(response_json), key=lambda e: e.json_path)  # all errors, stable order
        #lambda is python way of writing function  ie lambda e: e.json_path, it tries to get list of errors and its json path
        #way of telling how to sort
        # sorted(["banana", "Kiwi", "apple"], key=str.lower)
        # ['apple', 'banana', 'Kiwi']      ← case-insensitive

        #above returns sorted list, sorted by error path
        #below asserting non empty list if not [] , its false , test fails
        assert not errors, (
                f"Schema '{schema_name}' validation failed with {len(errors)} error(s):\n"
                + "\n".join(f"  {e.json_path}: {e.message}" for e in errors)
        )

    @staticmethod
    def validate_contract(data, contract: Type[BaseModel]):
        # data is parsed JSON : Accepts one dict (GET /users/{id}) or a list (GET /users),
        # so one method covers both single and list endpoints

        #Type[BaseModel] means a class that inherits from BaseModel (ex UserContract class) not an instance of you.
        #if data is already a list, its used as is. if its single dict, it gets wrapped in a list. This way lets one loop handle both GET/users and GET/users/{id}
        items = data if isinstance(data, list) else [data]

        #enumerate gives the position along with each item, so error message can say which user failed
        for index, item in enumerate(items):
            try:
                contract.model_validate(item)  # Pydantic v1: contract.parse_obj(item)
                #builds a UserContract from dictionary, checking the types, required files and Literal values.

            except ValidationError as e:
                #catches only Pydantic validation failures, any other kind of error still surfaces as real bug

                # AssertionError: same failure type as our other validators, and lets
                # test_backward_compat use pytest.raises(AssertionError, match="Contract violation")
                # "from None" drops the chained ValidationError traceback, since {e} already includes it - None avoids printing same error twice
                raise AssertionError(
                    f"Contract violation at item {index} (id={item.get('id')}):\n{e}"
                ) from None
        #Note if any test fails during setup or teardown (whether its ValidationError or any error)- then its classified as ERROR ie in outputlog/report, if during test call(in test case) - its categorised as FAILURE , this is done by pytest
        #Pytest runs each test in three phases: setup (fixtures), call (the test body) and teardown (fixture cleanup). Any exception during call counts as a test failure. Any exception during setup or teardown counts as an error, because the test never got a fair chance to run.
        #if both Validation and Assertion Error are added in the flow - which one gets printed in log? Ans : Pytest always reports the last exception raised, the one that actually left your test. With the conversion, ValidationError gets caught and replaced, so AssertionError is what leaves.