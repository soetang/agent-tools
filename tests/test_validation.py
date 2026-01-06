"""Tests for validation module."""

import pytest

from agent_tools.validation import (
    ToolExecutionError,
    validate_tool_arguments,
)


def test_validate_tool_arguments_success():
    """Test successful validation."""
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "integer"},
        },
        "required": ["name", "age"],
    }

    arguments = {"name": "Alice", "age": 30}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is True
    assert error is None


def test_validate_tool_arguments_missing_required():
    """Test validation fails for missing required parameter."""
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
            "age": {"type": "integer"},
        },
        "required": ["name", "age"],
    }

    arguments = {"name": "Alice"}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "Missing required parameter 'age'" in error


def test_validate_tool_arguments_unknown_parameter():
    """Test validation fails for unknown parameter."""
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
        },
        "required": ["name"],
    }

    arguments = {"name": "Alice", "unknown_param": "value"}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "Unknown parameter 'unknown_param'" in error
    assert "Valid parameters:" in error


def test_validate_tool_arguments_wrong_type_string():
    """Test validation fails for wrong type (expected string)."""
    schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string"},
        },
        "required": ["name"],
    }

    arguments = {"name": 123}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "must be string" in error


def test_validate_tool_arguments_wrong_type_integer():
    """Test validation fails for wrong type (expected integer)."""
    schema = {
        "type": "object",
        "properties": {
            "count": {"type": "integer"},
        },
        "required": ["count"],
    }

    arguments = {"count": "not a number"}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "must be integer" in error


def test_validate_tool_arguments_wrong_type_number():
    """Test validation fails for wrong type (expected number)."""
    schema = {
        "type": "object",
        "properties": {
            "temperature": {"type": "number"},
        },
        "required": ["temperature"],
    }

    arguments = {"temperature": "twenty"}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "must be number" in error


def test_validate_tool_arguments_wrong_type_boolean():
    """Test validation fails for wrong type (expected boolean)."""
    schema = {
        "type": "object",
        "properties": {
            "active": {"type": "boolean"},
        },
        "required": ["active"],
    }

    arguments = {"active": "true"}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "must be boolean" in error


def test_validate_tool_arguments_wrong_type_array():
    """Test validation fails for wrong type (expected array)."""
    schema = {
        "type": "object",
        "properties": {
            "items": {"type": "array"},
        },
        "required": ["items"],
    }

    arguments = {"items": "not a list"}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "must be array" in error


def test_validate_tool_arguments_wrong_type_object():
    """Test validation fails for wrong type (expected object)."""
    schema = {
        "type": "object",
        "properties": {
            "data": {"type": "object"},
        },
        "required": ["data"],
    }

    arguments = {"data": "not a dict"}

    is_valid, error = validate_tool_arguments("test_tool", schema, arguments)

    assert is_valid is False
    assert "must be object" in error


def test_validate_tool_arguments_number_accepts_int_and_float():
    """Test that number type accepts both int and float."""
    schema = {
        "type": "object",
        "properties": {
            "value": {"type": "number"},
        },
        "required": ["value"],
    }

    # Test with int
    is_valid1, error1 = validate_tool_arguments("test_tool", schema, {"value": 42})
    assert is_valid1 is True

    # Test with float
    is_valid2, error2 = validate_tool_arguments("test_tool", schema, {"value": 3.14})
    assert is_valid2 is True


def test_tool_execution_error_basic():
    """Test ToolExecutionError basic functionality."""
    error = ToolExecutionError("my_tool", "Something went wrong")

    assert error.tool_name == "my_tool"
    assert str(error) == "Something went wrong"
    assert error.original_error is None


def test_tool_execution_error_with_original():
    """Test ToolExecutionError with original error."""
    original = ValueError("Original error")
    error = ToolExecutionError("my_tool", "Friendly message", original)

    assert error.tool_name == "my_tool"
    assert str(error) == "Friendly message"
    assert error.original_error == original
