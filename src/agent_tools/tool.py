"""Tool registration and metadata management."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


@dataclass
class ToolMetadata:
    """Metadata for a registered tool.

    Attributes:
        name: The tool's name (function name by default).
        description: Brief description of what the tool does.
        parameters: JSON schema for the tool's parameters.
        function: The actual callable function.
    """

    name: str
    description: str
    parameters: dict[str, Any]
    function: Callable[..., Any]
    return_type: type | None = None


def tool(func: Callable[P, R]) -> Callable[P, R]:
    """Decorator to register a function as an agent tool.

    Extracts metadata from the function's signature and docstring,
    then registers it in the global tool registry.

    Args:
        func: The function to register as a tool.

    Returns:
        The original function, unchanged.

    Example:
        >>> @tool
        ... def get_weather(city: str, units: str = "celsius") -> dict:
        ...     '''Get current weather for a city.
        ...
        ...     Args:
        ...         city: The name of the city.
        ...         units: Temperature units (celsius or fahrenheit).
        ...
        ...     Returns:
        ...         Dictionary with temperature, conditions, humidity.
        ...     '''
        ...     return {"temp": 20, "conditions": "sunny"}
    """
    from agent_tools.registry import register_tool
    from agent_tools.schema import generate_schema

    metadata = generate_schema(func)
    register_tool(metadata)

    return func
