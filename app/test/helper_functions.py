from enum import Enum
from app.models import UserRole


def model_to_dict(model, exclude_fields=None):
    """Convert a SQLAlchemy model instance to a dictionary with enums flattened."""
    exclude_fields = exclude_fields or {"updated_at", "created_at", "user_id", "id"}
    result = {}

    for column in model.__table__.columns:
        if column.name in exclude_fields:
            continue

        value = getattr(model, column.name)
        # Convert Enums to their string values
        if hasattr(value, "value"):
            value = value.value
        result[column.name] = value

    return result


def get_column_default(column):
    """Return the Python-side default for a SQLAlchemy column, if available."""
    if column.default is None:
        return None
    arg = column.default.arg
    # If the default is a callable but requires no arguments, call it
    if callable(arg):
        try:
            return arg()
        except TypeError:
            # Could be SQL-side default like func.now(), ignore
            return None
    return arg


def assert_model_updated_in_db(model, payload, original_model, auto_fields=None):
    """Assert updated fields match payload and unchanged fields remain the same."""
    assert model is not None

    auto_fields = auto_fields or {"updated_at", "created_at"}
    model_dict = model_to_dict(model)

    # Updated fields
    for key, value in payload.items():
        db_value = model_dict[key]
        # Handle enums
        if isinstance(db_value, Enum):
            db_value = db_value.value
        if isinstance(value, Enum):
            value = value.value
        assert db_value == value, f"Field '{key}' expected {value} but got {db_value}"

    # Unchanged fields
    for key in model_dict.keys():
        if key not in payload and key not in auto_fields and hasattr(original_model, key):
            db_value = model_dict[key]
            orig_value = getattr(original_model, key)
            # Handle enums
            if isinstance(db_value, Enum):
                db_value = db_value.value
            if isinstance(orig_value, Enum):
                orig_value = orig_value.value
            assert db_value == orig_value, f"Field '{key}' should be unchanged"

    # Only assert updated_at if at least one field actually changed
    if "updated_at" in model_dict:
        changed = any(
            (model_dict[key] != getattr(original_model, key) if not isinstance(model_dict[key], Enum)
             else model_dict[key].value != getattr(original_model, key).value)
            for key in payload
        )
        if changed:
            assert model.updated_at > original_model.updated_at


def assert_model_created_in_db(model, payload, model_class, auto_fields=None):
    assert model is not None

    auto_fields = auto_fields or {"updated_at", "created_at", "user_id", "id"}
    model_dict = model_to_dict(model)

    # Check updated fields
    for key, value in payload.items():
        assert model_dict[key] == value

    # Get defaults
    defaults = {col.name: get_column_default(col) for col in model_class.__table__.columns}

    # Check other fields
    for key, value in model_dict.items():
        if key not in payload and key not in auto_fields:
            expected = defaults.get(key, None)
            assert value == expected, f"Field '{key}' expected {expected}, got {value}"

    # Optionally check created_at <= updated_at
    if "created_at" in model_dict and "updated_at" in model_dict:
        assert model_dict["created_at"] <= model_dict["updated_at"]


def assert_response_matches_payload(response_json, payload):
    for key, value in payload.items():
        if key in response_json:
            assert response_json[key] == value, f"Mismatch for key: {key} -> {response_json[key]} != {value}"


def assert_response_contains_payload(response_json, payload):
    """
    Assert that at least one item in the response list contains all key/value pairs from the payload.
    """
    if not isinstance(response_json, list):
        raise TypeError("response_json must be a list for assert_response_contains_payload")

    for item in response_json:
        if all(item.get(k) == v for k, v in payload.items()):
            return  # Found a matching item
    # If we get here, no matching item was found
    raise AssertionError(f"No item in response contains payload: {payload}")


def assert_422_error_response(response_json, msg: str):
    assert "detail" in response_json
    assert any(
        msg in err["msg"]
        for err in response_json["detail"]
    )
