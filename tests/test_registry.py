"""Tests for tool registry."""

from agent_tools.registry import ToolRegistry
from agent_tools.tool import ToolMetadata


def test_registry_register_and_get():
    """Test registering and retrieving tools."""
    registry = ToolRegistry()

    def dummy_func():
        pass

    metadata = ToolMetadata(
        name="test_tool",
        description="A test tool",
        parameters={"type": "object", "properties": {}},
        function=dummy_func,
    )

    registry.register(metadata)

    retrieved = registry.get("test_tool")
    assert retrieved is not None
    assert retrieved.name == "test_tool"
    assert retrieved.description == "A test tool"


def test_registry_get_nonexistent():
    """Test retrieving a non-existent tool."""
    registry = ToolRegistry()

    result = registry.get("nonexistent")
    assert result is None


def test_registry_list_all():
    """Test listing all registered tools."""
    registry = ToolRegistry()

    def dummy_func():
        pass

    metadata1 = ToolMetadata(
        name="tool1",
        description="First tool",
        parameters={"type": "object", "properties": {}},
        function=dummy_func,
    )

    metadata2 = ToolMetadata(
        name="tool2",
        description="Second tool",
        parameters={"type": "object", "properties": {}},
        function=dummy_func,
    )

    registry.register(metadata1)
    registry.register(metadata2)

    all_tools = registry.list_all()
    assert len(all_tools) == 2
    assert any(tool.name == "tool1" for tool in all_tools)
    assert any(tool.name == "tool2" for tool in all_tools)


def test_registry_clear():
    """Test clearing the registry."""
    registry = ToolRegistry()

    def dummy_func():
        pass

    metadata = ToolMetadata(
        name="test_tool",
        description="A test tool",
        parameters={"type": "object", "properties": {}},
        function=dummy_func,
    )

    registry.register(metadata)
    assert len(registry.list_all()) == 1

    registry.clear()
    assert len(registry.list_all()) == 0
