"""Global registry for managing registered tools."""

from agent_tools.tool import ToolMetadata


class ToolRegistry:
    """Central registry for all registered tools."""

    def __init__(self):
        self._tools: dict[str, ToolMetadata] = {}

    def register(self, metadata: ToolMetadata) -> None:
        """Register a tool in the registry.

        Args:
            metadata: The tool metadata to register.
        """
        self._tools[metadata.name] = metadata

    def get(self, name: str) -> ToolMetadata | None:
        """Get a tool by name.

        Args:
            name: The tool name.

        Returns:
            ToolMetadata if found, None otherwise.
        """
        return self._tools.get(name)

    def list_all(self) -> list[ToolMetadata]:
        """Get all registered tools.

        Returns:
            List of all tool metadata.
        """
        return list(self._tools.values())

    def clear(self) -> None:
        """Clear all registered tools (useful for testing)."""
        self._tools.clear()


# Global registry instance
_global_registry = ToolRegistry()


def register_tool(metadata: ToolMetadata) -> None:
    """Register a tool in the global registry."""
    _global_registry.register(metadata)


def get_registry() -> ToolRegistry:
    """Get the global tool registry."""
    return _global_registry
