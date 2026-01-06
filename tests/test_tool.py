"""Tests for tool decorator and metadata."""

from agent_tools.tool import ToolMetadata, tool


def test_tool_decorator_returns_metadata():
    """Test that @tool decorator returns ToolMetadata."""

    def test_func(x: int) -> int:
        """Test function.

        Args:
            x: An integer.

        Returns:
            The same integer.
        """
        return x
    
    metadata = tool(test_func)

    # @tool now returns ToolMetadata, not the function
    assert isinstance(metadata, ToolMetadata)
    assert metadata.name == "test_func"
    assert "test function" in metadata.description.lower()


def test_tool_metadata_contains_function():
    """Test that ToolMetadata contains the original function."""

    def add(a: int, b: int) -> int:
        """Add two numbers.

        Args:
            a: First number.
            b: Second number.

        Returns:
            Sum of a and b.
        """
        return a + b

    metadata = tool(add)
    
    # Metadata should contain the function
    assert metadata.function is add
    result = metadata.function(2, 3)
    assert result == 5
