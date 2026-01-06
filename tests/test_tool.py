"""Tests for tool decorator and metadata."""

from agent_tools import tool
from agent_tools.registry import get_registry


def test_tool_decorator_registers_function():
    """Test that @tool decorator registers function."""

    @tool
    def test_func(x: int) -> int:
        """Test function.

        Args:
            x: An integer.

        Returns:
            The same integer.
        """
        return x

    registry = get_registry()
    metadata = registry.get("test_func")

    assert metadata is not None
    assert metadata.name == "test_func"
    assert "test function" in metadata.description.lower()


def test_tool_decorator_preserves_function():
    """Test that @tool doesn't modify the function."""

    @tool
    def add(a: int, b: int) -> int:
        """Add two numbers.

        Args:
            a: First number.
            b: Second number.

        Returns:
            Sum of a and b.
        """
        return a + b

    result = add(2, 3)
    assert result == 5
