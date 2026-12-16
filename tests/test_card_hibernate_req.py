import pytest
import jsonschema
import json

SCHEMA_FILE = "card.hibernate.req.notecard.api.json"

def test_valid_req(schema):
    """Tests a minimal valid request using 'req'."""
    jsonschema.validate(instance={"req": "card.hibernate"}, schema=schema)

def test_valid_cmd(schema):
    """Tests a minimal valid request using 'cmd'."""
    jsonschema.validate(instance={"cmd": "card.hibernate"}, schema=schema)

def test_invalid_no_req_or_cmd(schema):
    """Tests invalid request missing req/cmd."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={}, schema=schema)
    assert "is not valid under any of the given schemas" in str(excinfo.value)

def test_invalid_both_req_and_cmd(schema):
    """Tests invalid request having both req and cmd."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"req": "card.hibernate", "cmd": "card.hibernate"}, schema=schema)
    assert "is valid under each of" in str(excinfo.value)

@pytest.mark.parametrize("key", ["req", "cmd"])
def test_invalid_additional_property(schema, key):
    """Tests that an unknown argument is rejected."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={key: "card.hibernate", "extra": "field"}, schema=schema)
    assert "Unevaluated properties are not allowed ('extra' was unexpected)" in str(excinfo.value)

@pytest.mark.parametrize("field,value", [
    ("charging", True),
    ("charging", False),
    ("reset", True),
    ("reset", False),
    ("seconds", 1800),
    ("seconds", -1),
    ("set", True),
    ("set", False),
    ("usb", True),
    ("usb", False),
    ("voff", -1),
])
def test_valid_field(schema, field, value):
    """Tests valid values for each field."""
    jsonschema.validate(instance={"req": "card.hibernate", field: value}, schema=schema)

@pytest.mark.parametrize("field,value,expected", [
    ("charging", "true", "boolean"),
    ("reset", "true", "boolean"),
    ("seconds", "60", "integer"),
    ("set", "true", "boolean"),
    ("usb", "true", "boolean"),
    ("voff", "3.4", "number"),
    ("von", "3.4", "number"),
])
def test_invalid_type(schema, field, value, expected):
    """Tests that each field rejects a value of the wrong type."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"req": "card.hibernate", field: value}, schema=schema)
    assert f"is not of type '{expected}'" in str(excinfo.value)

@pytest.mark.parametrize("args", [
    {"voff": 3.4, "von": 3.7},
    {"voff": 3, "von": 4},
    {"voff": 3.4, "von": 3.7, "seconds": 1800},
    {"voff": 3.4, "von": 3.7, "set": False, "reset": False},
    # Turning automatic hibernation off can be combined with manual hibernation
    {"voff": -1, "set": True, "usb": True},
    {"voff": -1, "reset": True},
    # Notecard treats 0 the same as an absent argument
    {"voff": 0, "set": True},
    {"von": 0},
])
def test_valid_combination(schema, args):
    """Tests argument combinations that Notecard accepts."""
    jsonschema.validate(instance={"req": "card.hibernate", **args}, schema=schema)

@pytest.mark.parametrize("key", ["req", "cmd"])
@pytest.mark.parametrize("args,expected", [
    ({"voff": 3.4}, "'von' is a required property"),
    ({"voff": 3.4, "von": 0}, "0 is less than or equal to the minimum of 0"),
    ({"von": 3.7}, "'voff' is a required property"),
    ({"voff": 0, "von": 3.7}, "0 should not be valid under {'const': 0}"),
])
def test_invalid_unpaired_thresholds(schema, key, args, expected):
    """Tests that voff and von must be set together."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={key: "card.hibernate", **args}, schema=schema)
    assert expected in str(excinfo.value)

@pytest.mark.parametrize("key", ["req", "cmd"])
@pytest.mark.parametrize("field", ["set", "reset"])
def test_invalid_manual_with_automatic(schema, key, field):
    """Tests that manual and automatic hibernation can't be combined."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={key: "card.hibernate", "voff": 3.4, "von": 3.7, field: True}, schema=schema)
    assert "False was expected" in str(excinfo.value)

def test_seconds_below_minimum(schema):
    """Tests that -1 is the only negative value for seconds."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"req": "card.hibernate", "seconds": -2}, schema=schema)
    assert "-2 is less than the minimum of -1" in str(excinfo.value)

def test_validate_samples_from_schema(schema, schema_samples):
    """Tests that samples in the schema definition are valid."""
    for sample in schema_samples:
        sample_json_str = sample.get("json")
        if not sample_json_str:
            pytest.fail(f"Sample missing 'json' field: {sample.get('description', 'Unnamed sample')}")
        try:
            instance = json.loads(sample_json_str)
        except json.JSONDecodeError as e:
            pytest.fail(f"Failed to parse sample JSON: {sample_json_str}\nError: {e}")

        jsonschema.validate(instance=instance, schema=schema)
