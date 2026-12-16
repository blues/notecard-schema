import pytest
import jsonschema
import json

SCHEMA_FILE = "card.power.notify.req.notecard.api.json"

def test_valid_req(schema):
    """Tests a minimal valid request using 'req'."""
    jsonschema.validate(instance={"req": "card.power.notify"}, schema=schema)

def test_valid_cmd(schema):
    """Tests a minimal valid request using 'cmd'."""
    jsonschema.validate(instance={"cmd": "card.power.notify"}, schema=schema)

def test_invalid_no_req_or_cmd(schema):
    """Tests invalid request missing req/cmd."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={}, schema=schema)
    assert "is not valid under any of the given schemas" in str(excinfo.value)

def test_invalid_both_req_and_cmd(schema):
    """Tests invalid request having both req and cmd."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"req": "card.power.notify", "cmd": "card.power.notify"}, schema=schema)
    assert "is valid under each of" in str(excinfo.value)

@pytest.mark.parametrize("key", ["req", "cmd"])
def test_invalid_additional_property(schema, key):
    """Tests that an unknown argument is rejected."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={key: "card.power.notify", "extra": "field"}, schema=schema)
    assert "Unevaluated properties are not allowed ('extra' was unexpected)" in str(excinfo.value)

@pytest.mark.parametrize("field,value", [
    ("mode", "usb"),
    ("mode", "charging"),
    ("mode", "usb,charging"),
    ("mode", "charging,usb"),
    ("mode", "off"),
    ("mode", "-"),
    ("seconds", 60),
    ("seconds", -1),
    ("sync", True),
    ("sync", False),
])
def test_valid_field(schema, field, value):
    """Tests valid values for each field."""
    jsonschema.validate(instance={"req": "card.power.notify", field: value}, schema=schema)

@pytest.mark.parametrize("field,value,expected", [
    ("mode", 1, "string"),
    ("seconds", "60", "integer"),
    ("sync", "true", "boolean"),
])
def test_invalid_type(schema, field, value, expected):
    """Tests that each field rejects a value of the wrong type."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"req": "card.power.notify", field: value}, schema=schema)
    assert f"is not of type '{expected}'" in str(excinfo.value)

@pytest.mark.parametrize("mode", ["", "battery", "usb,", "usb, charging", "usb,off", "-,usb"])
def test_mode_invalid_list(schema, mode):
    """Tests mode values that aren't a list of power sources, off, or -."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"req": "card.power.notify", "mode": mode}, schema=schema)
    assert "does not match" in str(excinfo.value)

def test_seconds_below_minimum(schema):
    """Tests that -1 is the only negative value for seconds."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"req": "card.power.notify", "seconds": -2}, schema=schema)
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
