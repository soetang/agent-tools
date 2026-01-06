"""Comprehensive tests for Phase 1 - Tool Metadata Generation."""

from typing import Optional

import pytest

from agent_tools import tool


def test_tool_decorator_with_various_types():
    """Test @tool decorator works with various parameter types."""

    def simple_function(name: str, age: int) -> str:
        """A simple function with basic types.

        Args:
            name: User's name.
            age: User's age.

        Returns:
            A greeting message.
        """
        return f"Hello {name}, you are {age} years old"

    metadata = tool(simple_function)

    assert metadata is not None
    assert metadata.name == "simple_function"
    assert metadata.parameters["properties"]["name"]["type"] == "string"
    assert metadata.parameters["properties"]["age"]["type"] == "integer"
    assert "name" in metadata.parameters["required"]
    assert "age" in metadata.parameters["required"]

    # Test execution still works via metadata.function
    result = metadata.function("Alice", 30)
    assert result == "Hello Alice, you are 30 years old"


def test_tool_with_optional_parameters():
    """Test tool with optional parameters."""

    def optional_params(required: str, optional: Optional[str] = None) -> str:
        """Function with optional parameters.

        Args:
            required: A required parameter.
            optional: An optional parameter.

        Returns:
            Concatenated string.
        """
        return f"{required} {optional or 'default'}"

    metadata = tool(optional_params)

    assert metadata is not None
    assert "required" in metadata.parameters["required"]
    assert "optional" not in metadata.parameters["required"]

    # Test execution
    assert metadata.function("Test") == "Test default"
    assert metadata.function("Test", "Value") == "Test Value"


def test_tool_with_list_parameters():
    """Test tool with list parameters."""

    def list_function(items: list[str], numbers: list[int]) -> dict:
        """Function with list parameters.

        Args:
            items: A list of strings.
            numbers: A list of integers.

        Returns:
            Dictionary with counts.
        """
        return {"item_count": len(items), "number_count": len(numbers)}

    metadata = tool(list_function)

    assert metadata is not None
    items_schema = metadata.parameters["properties"]["items"]
    assert items_schema["type"] == "array"
    assert items_schema["items"]["type"] == "string"

    numbers_schema = metadata.parameters["properties"]["numbers"]
    assert numbers_schema["type"] == "array"
    assert numbers_schema["items"]["type"] == "integer"

    # Test execution
    result = metadata.function(["a", "b"], [1, 2, 3])
    assert result == {"item_count": 2, "number_count": 3}


def test_tool_with_dict_parameter():
    """Test tool with dict parameter."""

    def dict_function(data: dict) -> dict:
        """Function with dict parameter.

        Args:
            data: A dictionary of data.

        Returns:
            The same dictionary.
        """
        return data

    metadata = tool(dict_function)

    assert metadata is not None
    data_schema = metadata.parameters["properties"]["data"]
    assert data_schema["type"] == "object"

    # Test execution
    test_data = {"key": "value"}
    result = metadata.function(test_data)
    assert result == test_data


def test_tool_with_boolean_and_float():
    """Test tool with boolean and float parameters."""

    def boolean_function(is_active: bool, count: float) -> str:
        """Function with boolean and float parameters.

        Args:
            is_active: Whether something is active.
            count: A floating point number.

        Returns:
            Status message.
        """
        return f"Active: {is_active}, Count: {count}"

    metadata = tool(boolean_function)

    assert metadata is not None
    is_active_schema = metadata.parameters["properties"]["is_active"]
    assert is_active_schema["type"] == "boolean"

    count_schema = metadata.parameters["properties"]["count"]
    assert count_schema["type"] == "number"

    # Test execution
    result = metadata.function(True, 3.14)
    assert result == "Active: True, Count: 3.14"


def test_multiple_tools_can_be_created():
    """Test that multiple tools can be created independently."""

    def tool1(x: int) -> int:
        """First tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    def tool2(x: int) -> int:
        """Second tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    def tool3(x: int) -> int:
        """Third tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    metadata1 = tool(tool1)
    metadata2 = tool(tool2)
    metadata3 = tool(tool3)

    # All tools should be independent ToolMetadata objects
    assert metadata1.name == "tool1"
    assert metadata2.name == "tool2"
    assert metadata3.name == "tool3"

    # Test they can be used in a list for an Agent
    all_tools = [metadata1, metadata2, metadata3]
    assert len(all_tools) == 3
    assert all([hasattr(t, "function") for t in all_tools])
