import pytest
import jsonschema
import json
SCHEMA_FILE = "card.carrier.rsp.notecard.api.json"

def test_minimal_valid_rsp(schema):
    """Tests a minimal valid response with only required fields."""
    instance = {"mode": "off"}
    jsonschema.validate(instance=instance, schema=schema)

def test_missing_required_mode(schema):
    """Tests that mode is required."""
    instance = {}
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance=instance, schema=schema)
    assert "'mode' is a required property" in str(excinfo.value)

def test_valid_rsp_with_mode(schema):
    """Tests a valid response with the mode field."""
    instance = {"mode": "charging"}
    jsonschema.validate(instance=instance, schema=schema)
    instance = {"mode": "off"}
    jsonschema.validate(instance=instance, schema=schema)

def test_mode_invalid_enum(schema):
    """Tests an invalid mode enum value."""
    instance = {"mode": "invalid"}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=instance, schema=schema)

def test_mode_invalid_type(schema):
    """Tests invalid type for mode."""
    instance = {"mode": 123}
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance=instance, schema=schema)
    assert "123 is not of type 'string'" in str(excinfo.value)

def test_valid_rsp_with_charging(schema):
    """Tests a valid response with the charging field."""
    instance = {"mode": "charging", "charging": True}
    jsonschema.validate(instance=instance, schema=schema)

def test_charging_invalid_type(schema):
    """Tests invalid type for charging."""
    instance = {"mode": "off", "charging": "true"}
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance=instance, schema=schema)
    assert "'true' is not of type 'boolean'" in str(excinfo.value)

def test_valid_rsp_all_fields(schema):
    """Tests a valid response with both fields."""
    instance = {"mode": "charging", "charging": True}
    jsonschema.validate(instance=instance, schema=schema)

def test_valid_additional_property(schema):
    """Tests valid response with an additional property (allowed by default)."""
    instance = {"mode": "off", "extra": 123}
    jsonschema.validate(instance=instance, schema=schema)

def test_valid_set(schema):
    """Tests valid set field."""
    jsonschema.validate(instance={"mode": "charging", "set": True}, schema=schema)
    jsonschema.validate(instance={"mode": "charging", "set": False}, schema=schema)

def test_set_invalid_type(schema):
    """Tests invalid type for set."""
    with pytest.raises(jsonschema.ValidationError) as excinfo:
        jsonschema.validate(instance={"mode": "charging", "set": "true"}, schema=schema)
    assert "'true' is not of type 'boolean'" in str(excinfo.value)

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
