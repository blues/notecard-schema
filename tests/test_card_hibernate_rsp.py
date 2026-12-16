import pytest
import jsonschema
import json

SCHEMA_FILE = "card.hibernate.rsp.notecard.api.json"

def test_minimal_valid_rsp(schema):
    """Tests a minimal valid response (empty object)."""
    jsonschema.validate(instance={}, schema=schema)

def test_invalid_additional_property(schema):
    """Tests that an unknown field is rejected."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"extra": "field"}, schema=schema)
    assert "Unevaluated properties are not allowed ('extra' was unexpected)" in str(excinfo.value)

@pytest.mark.parametrize("field,value", [
    ("charging", True),
    ("charging", False),
    ("on", True),
    ("on", False),
    ("seconds", 3600),
    ("status", "not hibernating because charging"),
    ("usb", True),
    ("usb", False),
    ("voff", 3.4),
    ("voltage", 3.71),
    ("von", 3.7),
])
def test_valid_field(schema, field, value):
    """Tests valid values for each field."""
    jsonschema.validate(instance={field: value}, schema=schema)

@pytest.mark.parametrize("field,value,expected", [
    ("charging", "true", "boolean"),
    ("on", "true", "boolean"),
    ("seconds", "60", "integer"),
    ("status", 1, "string"),
    ("usb", "true", "boolean"),
    ("voff", "3.4", "number"),
    ("voltage", "3.4", "number"),
    ("von", "3.4", "number"),
])
def test_invalid_type(schema, field, value, expected):
    """Tests that each field rejects a value of the wrong type."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={field: value}, schema=schema)
    assert f"is not of type '{expected}'" in str(excinfo.value)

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
