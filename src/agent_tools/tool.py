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


def tool(func: Callable[P, R]) -> ToolMetadata:
    """Decorator to convert a function into tool metadata.

    Extracts metadata from the function's signature and docstring,
    and returns a ToolMetadata object that can be passed to an Agent.

    Args:
        func: The function to convert to a tool.

    Returns:
        ToolMetadata object containing the function and its schema.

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
        ...
        >>> agent = Agent(tools=[get_weather])
    """
    from agent_tools.schema import generate_schema

    return generate_schema(func)
