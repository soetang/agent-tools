"""Tests for tool executor."""

import pytest

from agent_tools.executor import ToolExecutor, format_tool_result
from agent_tools.schema import generate_schema
from agent_tools.validation import ToolExecutionError


def _create_executor_with_tool(func):
    """Helper to create an executor with a single tool."""
    metadata = generate_schema(func)
    return ToolExecutor({metadata.name: metadata}), metadata.name


def test_execute_tool_call_success():
    """Test successful tool execution."""

    def add(a: int, b: int) -> int:
        """Add two numbers.

        Args:
            a: First number.
            b: Second number.

        Returns:
            Sum of a and b.
        """
        return a + b

    executor, tool_name = _create_executor_with_tool(add)
    result = executor.execute_tool_call(tool_name, {"a": 5, "b": 3})

    assert result == 8


def test_execute_tool_call_with_optional_params():
    """Test tool execution with optional parameters."""

    def greet(name: str, greeting: str = "Hello") -> str:
        """Greet someone.

        Args:
            name: Person's name.
            greeting: Greeting message.

        Returns:
            Greeting string.
        """
        return f"{greeting} {name}"

    executor, tool_name = _create_executor_with_tool(greet)

    # With optional parameter
    result1 = executor.execute_tool_call(tool_name, {"name": "Alice", "greeting": "Hi"})
    assert result1 == "Hi Alice"

    # Without optional parameter
    result2 = executor.execute_tool_call(tool_name, {"name": "Bob"})
    assert result2 == "Hello Bob"


def test_execute_tool_call_missing_required_param():
    """Test that missing required parameter raises error."""

    def multiply(a: int, b: int) -> int:
        """Multiply two numbers.

        Args:
            a: First number.
            b: Second number.

        Returns:
            Product of a and b.
        """
        return a * b

    executor, tool_name = _create_executor_with_tool(multiply)

    with pytest.raises(ToolExecutionError, match="Missing required parameter 'b'"):
        executor.execute_tool_call(tool_name, {"a": 5})


def test_execute_tool_call_wrong_type():
    """Test that wrong parameter type raises error."""

    def process(count: int) -> str:
        """Process count items.

        Args:
            count: Number of items.

        Returns:
            Status message.
        """
        return f"Processed {count} items"

    executor, tool_name = _create_executor_with_tool(process)

    with pytest.raises(ToolExecutionError, match="must be integer"):
        executor.execute_tool_call(tool_name, {"count": "not a number"})


def test_execute_tool_call_unknown_param():
    """Test that unknown parameter raises error."""

    def divide(a: int, b: int) -> float:
        """Divide two numbers.

        Args:
            a: Numerator.
            b: Denominator.

        Returns:
            Result of division.
        """
        return a / b

    executor, tool_name = _create_executor_with_tool(divide)

    with pytest.raises(ToolExecutionError, match="Unknown parameter 'c'"):
        executor.execute_tool_call(tool_name, {"a": 10, "b": 2, "c": 5})


def test_execute_tool_call_nonexistent_tool():
    """Test that calling non-existent tool raises error."""

    def dummy(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    executor, _ = _create_executor_with_tool(dummy)

    with pytest.raises(ToolExecutionError, match="Tool 'nonexistent' not found"):
        executor.execute_tool_call("nonexistent", {})


def test_execute_tool_call_execution_failure():
    """Test that tool execution failures are caught."""

    def failing_tool(x: int) -> int:
        """A tool that fails.

        Args:
            x: A number.

        Returns:
            Never returns.
        """
        raise ValueError("Something went wrong")

    executor, tool_name = _create_executor_with_tool(failing_tool)

    with pytest.raises(ToolExecutionError, match="Tool execution failed"):
        executor.execute_tool_call(tool_name, {"x": 5})


def test_execute_search_tools():
    """Test executing the special search_tools function."""

    def example_tool(x: int) -> int:
        """Example tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    executor, _ = _create_executor_with_tool(example_tool)
    result = executor.execute_tool_call(
        "search_tools", {"query": "example", "detail_level": "names"}
    )

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0]["name"] == "example_tool"


def test_format_tool_result_dict():
    """Test formatting dict results."""
    result = {"status": "success", "value": 42}
    formatted = format_tool_result("test_tool", result)

    assert isinstance(formatted, str)
    assert "status" in formatted
    assert "success" in formatted
    assert "42" in formatted


def test_format_tool_result_list():
    """Test formatting list results."""
    result = [1, 2, 3, 4, 5]
    formatted = format_tool_result("test_tool", result)

    assert isinstance(formatted, str)
    assert "1" in formatted
    assert "5" in formatted


def test_format_tool_result_string():
    """Test formatting string results."""
    result = "This is a result"
    formatted = format_tool_result("test_tool", result)

    assert formatted == result


def test_format_tool_result_other():
    """Test formatting other types."""
    result = 42
    formatted = format_tool_result("test_tool", result)

    assert formatted == "42"
