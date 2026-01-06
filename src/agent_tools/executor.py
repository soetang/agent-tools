"""Tool call execution and result handling."""

import json
from typing import Any

from agent_tools.tool import ToolMetadata
from agent_tools.validation import ToolExecutionError, validate_tool_arguments


class ToolExecutor:
    """Executes tool calls and handles results."""

    def __init__(self, tools: dict[str, ToolMetadata]):
        """Initialize executor with available tools.

        Args:
            tools: Dictionary mapping tool names to ToolMetadata.
        """
        self.tools = tools

    def execute_tool_call(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        """Execute a tool call by name with given arguments.

        Args:
            tool_name: Name of the tool to call.
            arguments: Arguments to pass to the tool.

        Returns:
            Tool execution result.

        Raises:
            ToolExecutionError: If validation or execution fails.
        """
        # Special handling for search_tools
        if tool_name == "search_tools":
            # search_tools searches within the executor's tools
            try:
                from agent_tools.search import _search_in_tools

                return _search_in_tools(list(self.tools.values()), **arguments)
            except Exception as e:
                raise ToolExecutionError(
                    tool_name="search_tools",
                    message=f"Failed to search tools: {str(e)}",
                    original_error=e,
                )

        # Get tool from tools dict
        tool_metadata = self.tools.get(tool_name)

        if tool_metadata is None:
            raise ToolExecutionError(
                tool_name=tool_name,
                message=(
                    f"Tool '{tool_name}' not found. "
                    "Use search_tools to discover available tools."
                ),
            )

        # Validate arguments against schema
        is_valid, error_msg = validate_tool_arguments(
            tool_name=tool_name,
            parameters_schema=tool_metadata.parameters,
            arguments=arguments,
        )

        if not is_valid:
            raise ToolExecutionError(
                tool_name=tool_name, message=error_msg or "Validation failed"
            )

        # Execute tool
        try:
            result = tool_metadata.function(**arguments)
            return result
        except Exception as e:
            # Create user-friendly error message
            raise ToolExecutionError(
                tool_name=tool_name,
                message=f"Tool execution failed: {str(e)}",
                original_error=e,
            )


def format_tool_result(tool_name: str, result: Any) -> str:
    """Format tool execution result for agent consumption.

    Args:
        tool_name: Name of the tool that was called.
        result: The result returned by the tool.

    Returns:
        Formatted result string.
    """
    # Convert result to JSON if possible
    if isinstance(result, (dict, list)):
        return json.dumps(result, indent=2)
    elif isinstance(result, str):
        return result
    else:
        return str(result)
