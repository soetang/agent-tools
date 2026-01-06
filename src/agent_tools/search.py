"""Tool search and discovery functionality."""

import re
from collections.abc import Callable
from enum import Enum
from typing import Any

from agent_tools.registry import get_registry
from agent_tools.tool import ToolMetadata


class DetailLevel(str, Enum):
    """Level of detail to return in search results."""

    NAMES = "names"
    DESCRIPTIONS = "descriptions"
    FULL = "full"


def _search_in_tools(
    tools: list[ToolMetadata],
    query: str = "",
    detail_level: DetailLevel | str = DetailLevel.DESCRIPTIONS,
) -> list[dict[str, Any]]:
    """Search for tools matching a query string in a given list of tools.

    Args:
        tools: List of ToolMetadata to search within.
        query: Search query (regex pattern or keyword). Empty string returns all tools.
        detail_level: How much information to return.

    Returns:
        List of tool information dictionaries matching the query.
    """
    # Filter by query
    if query:
        pattern = re.compile(query, re.IGNORECASE)
        matching_tools = [
            tool
            for tool in tools
            if pattern.search(tool.name) or pattern.search(tool.description)
        ]
    else:
        matching_tools = tools

    # Format based on detail level
    if isinstance(detail_level, str):
        detail_level = DetailLevel(detail_level)

    if detail_level == DetailLevel.NAMES:
        return [{"name": tool.name} for tool in matching_tools]

    elif detail_level == DetailLevel.DESCRIPTIONS:
        return [
            {"name": tool.name, "description": tool.description}
            for tool in matching_tools
        ]

    else:  # FULL
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
            }
            for tool in matching_tools
        ]


def search_tools(
    query: str = "",
    detail_level: DetailLevel | str = DetailLevel.DESCRIPTIONS,
) -> list[dict[str, Any]]:
    """Search for tools matching a query string.

    This is the primary tool discovery mechanism. Agents call this function
    to find available tools based on keywords.

    NOTE: This function uses the global registry. When using Agent class,
    search happens within the agent's tools automatically.

    Args:
        query: Search query (regex pattern or keyword). Empty string returns all tools.
        detail_level: How much information to return:
            - "names": Just tool names
            - "descriptions": Names and descriptions
            - "full": Complete tool definitions with JSON schemas

    Returns:
        List of tool information dictionaries matching the query.

    Example:
        >>> search_tools("weather", detail_level="full")
        [{"name": "get_weather", "description": "...", "parameters": {...}}]
    """
    registry = get_registry()
    all_tools = registry.list_all()
    return _search_in_tools(all_tools, query, detail_level)


SearchFunction = Callable[[str, DetailLevel | str], list[dict[str, Any]]]


def create_search_tool_definition(
    search_fn: SearchFunction = search_tools,
) -> dict[str, Any]:
    """Create the JSON tool definition for the search_tools function.

    This definition is the ONLY tool loaded in the initial system prompt.

    Args:
        search_fn: The search function to use (allows custom implementations).

    Returns:
        Tool definition in Mistral's tool calling format.
    """
    return {
        "type": "function",
        "function": {
            "name": "search_tools",
            "description": (
                "Search for available tools by keyword or regex pattern. "
                "Use this to discover what tools are available before calling them. "
                "Returns tool information at the specified detail level."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "Search query (keyword or regex). "
                            "Empty string returns all available tools."
                        ),
                    },
                    "detail_level": {
                        "type": "string",
                        "enum": ["names", "descriptions", "full"],
                        "description": (
                            "Level of detail: "
                            "'names' = just tool names, "
                            "'descriptions' = names + descriptions, "
                            "'full' = complete schemas with parameters"
                        ),
                        "default": "descriptions",
                    },
                },
                "required": ["query"],
            },
        },
    }
