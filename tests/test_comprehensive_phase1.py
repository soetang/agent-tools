"""Comprehensive tests for Phase 1 - Tool Registration & Schema Generation."""

from typing import Optional

import pytest

from agent_tools import tool
from agent_tools.registry import get_registry


def test_tool_decorator_with_various_types():
    """Test @tool decorator works with various parameter types."""

    @tool
    def simple_function(name: str, age: int) -> str:
        """A simple function with basic types.

        Args:
            name: User's name.
            age: User's age.

        Returns:
            A greeting message.
        """
        return f"Hello {name}, you are {age} years old"

    registry = get_registry()
    metadata = registry.get("simple_function")

    assert metadata is not None
    assert metadata.name == "simple_function"
    assert metadata.parameters["properties"]["name"]["type"] == "string"
    assert metadata.parameters["properties"]["age"]["type"] == "integer"
    assert "name" in metadata.parameters["required"]
    assert "age" in metadata.parameters["required"]

    # Test execution still works
    result = simple_function("Alice", 30)
    assert result == "Hello Alice, you are 30 years old"


def test_tool_with_optional_parameters():
    """Test tool with optional parameters."""

    @tool
    def optional_params(required: str, optional: Optional[str] = None) -> str:
        """Function with optional parameters.

        Args:
            required: A required parameter.
            optional: An optional parameter.

        Returns:
            Concatenated string.
        """
        return f"{required} {optional or 'default'}"

    registry = get_registry()
    metadata = registry.get("optional_params")

    assert metadata is not None
    assert "required" in metadata.parameters["required"]
    assert "optional" not in metadata.parameters["required"]

    # Test execution
    assert optional_params("Test") == "Test default"
    assert optional_params("Test", "Value") == "Test Value"


def test_tool_with_list_parameters():
    """Test tool with list parameters."""

    @tool
    def list_function(items: list[str], numbers: list[int]) -> dict:
        """Function with list parameters.

        Args:
            items: A list of strings.
            numbers: A list of integers.

        Returns:
            Dictionary with counts.
        """
        return {"item_count": len(items), "number_count": len(numbers)}

    registry = get_registry()
    metadata = registry.get("list_function")

    assert metadata is not None
    items_schema = metadata.parameters["properties"]["items"]
    assert items_schema["type"] == "array"
    assert items_schema["items"]["type"] == "string"

    numbers_schema = metadata.parameters["properties"]["numbers"]
    assert numbers_schema["type"] == "array"
    assert numbers_schema["items"]["type"] == "integer"

    # Test execution
    result = list_function(["a", "b"], [1, 2, 3])
    assert result == {"item_count": 2, "number_count": 3}


def test_tool_with_dict_parameter():
    """Test tool with dict parameter."""

    @tool
    def dict_function(data: dict) -> dict:
        """Function with dict parameter.

        Args:
            data: A dictionary of data.

        Returns:
            The same dictionary.
        """
        return data

    registry = get_registry()
    metadata = registry.get("dict_function")

    assert metadata is not None
    data_schema = metadata.parameters["properties"]["data"]
    assert data_schema["type"] == "object"

    # Test execution
    test_data = {"key": "value"}
    result = dict_function(test_data)
    assert result == test_data


def test_tool_with_boolean_and_float():
    """Test tool with boolean and float parameters."""

    @tool
    def boolean_function(is_active: bool, count: float) -> str:
        """Function with boolean and float parameters.

        Args:
            is_active: Whether something is active.
            count: A floating point number.

        Returns:
            Status message.
        """
        return f"Active: {is_active}, Count: {count}"

    registry = get_registry()
    metadata = registry.get("boolean_function")

    assert metadata is not None
    is_active_schema = metadata.parameters["properties"]["is_active"]
    assert is_active_schema["type"] == "boolean"

    count_schema = metadata.parameters["properties"]["count"]
    assert count_schema["type"] == "number"

    # Test execution
    result = boolean_function(True, 3.14)
    assert result == "Active: True, Count: 3.14"


def test_multiple_tools_registered():
    """Test that multiple tools can be registered."""

    @tool
    def tool1(x: int) -> int:
        """First tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    @tool
    def tool2(x: int) -> int:
        """Second tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    @tool
    def tool3(x: int) -> int:
        """Third tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    registry = get_registry()
    all_tools = registry.list_all()

    # Should have at least these 3 tools (may have more from other tests)
    tool_names = [t.name for t in all_tools]
    assert "tool1" in tool_names
    assert "tool2" in tool_names
    assert "tool3" in tool_names
