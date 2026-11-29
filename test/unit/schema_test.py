from main import add
from schema import function_to_schema


def test_schema_for_add():
    schema = function_to_schema(add)

    assert schema["type"] == "function"
    function = schema["function"]
    assert function["name"] == "add"
    assert function["description"] == "This functions take two integer arguments and gives their sum"
    assert function["parameters"]["properties"] == {
        "a": {"type": "integer"},
        "b": {"type": "integer"},
    }
    assert function["parameters"]["required"] == ["a", "b"]


def test_parameter_with_default_is_listed_but_not_required():
    def greet(name: str, times: int = 1):
        """Say hello."""

    parameters = function_to_schema(greet)["function"]["parameters"]

    assert list(parameters["properties"]) == ["name", "times"]
    assert parameters["required"] == ["name"]
