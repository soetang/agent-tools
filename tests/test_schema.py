"""Tests for schema generation."""

import pytest

from agent_tools.schema import generate_schema


def test_generate_schema_basic_types():
    """Test schema generation for basic types."""

    def func(name: str, age: int, score: float, active: bool) -> dict:
        """Test function for schema generation."""
        return {}

    schema = generate_schema(func)

    assert schema.parameters["properties"]["name"]["type"] == "string"
    assert schema.parameters["properties"]["age"]["type"] == "integer"
    assert schema.parameters["properties"]["score"]["type"] == "number"
    assert schema.parameters["properties"]["active"]["type"] == "boolean"
    assert "Test function" in schema.description


def test_generate_schema_required_vs_optional():
    """Test required vs optional parameter detection."""

    def func(required: str, optional: str = "default") -> None:
        """Test function for parameter detection."""
        pass

    schema = generate_schema(func)

    assert "required" in schema.parameters["required"]
    assert "optional" not in schema.parameters["required"]


def test_generate_schema_missing_docstring():
    """Test that missing docstring raises error."""

    def func(x: int) -> int:
        return x

    with pytest.raises(ValueError, match="must have a docstring"):
        generate_schema(func)


def test_generate_schema_missing_type_hint():
    """Test that missing type hint raises error."""

    def func(x):
        """Function with missing type hint."""
        return x

    with pytest.raises(ValueError, match="must have type hint"):
        generate_schema(func)


def test_generate_schema_list_type():
    """Test schema generation for list types."""

    def func(items: list[str]) -> None:
        """Test function for list type."""
        pass

    schema = generate_schema(func)

    assert schema.parameters["properties"]["items"]["type"] == "array"
    assert schema.parameters["properties"]["items"]["items"]["type"] == "string"


def test_generate_schema_dict_type():
    """Test schema generation for dict types."""

    def func(data: dict) -> None:
        """Test function for dict type."""
        pass

    schema = generate_schema(func)

    assert schema.parameters["properties"]["data"]["type"] == "object"
