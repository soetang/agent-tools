"""Enhanced validation for tool parameters and schemas."""

from typing import Any


def validate_tool_arguments(
    tool_name: str,
    parameters_schema: dict[str, Any],
    arguments: dict[str, Any],
) -> tuple[bool, str | None]:
    """Validate tool arguments against JSON schema.

    Args:
        tool_name: Name of the tool being validated.
        parameters_schema: JSON schema for the tool's parameters.
        arguments: Arguments to validate.

    Returns:
        Tuple of (is_valid, error_message).
        If valid, error_message is None.
        If invalid, error_message contains user-friendly description.
    """
    try:
        # Check required parameters
        required = parameters_schema.get("required", [])
        for param in required:
            if param not in arguments:
                return (
                    False,
                    f"Missing required parameter '{param}' for tool '{tool_name}'",
                )

        # Check for unknown parameters
        properties = parameters_schema.get("properties", {})
        for param in arguments:
            if param not in properties:
                return (
                    False,
                    f"Unknown parameter '{param}' for tool '{tool_name}'. "
                    f"Valid parameters: {', '.join(properties.keys())}",
                )

        # Validate types
        for param_name, param_value in arguments.items():
            param_schema = properties[param_name]
            is_valid, error = _validate_type(param_name, param_value, param_schema)
            if not is_valid:
                return (False, f"Tool '{tool_name}': {error}")

        return (True, None)

    except Exception as e:
        return (False, f"Validation error for tool '{tool_name}': {str(e)}")


def _validate_type(
    param_name: str,
    value: Any,
    schema: dict[str, Any],
) -> tuple[bool, str | None]:
    """Validate a value against a JSON schema type.

    Args:
        param_name: Parameter name for error messages.
        value: Value to validate.
        schema: JSON schema for this parameter.

    Returns:
        Tuple of (is_valid, error_message).
    """
    expected_type = schema.get("type")

    if expected_type == "string" and not isinstance(value, str):
        return (
            False,
            f"Parameter '{param_name}' must be string, got {type(value).__name__}",
        )

    elif expected_type == "integer" and not isinstance(value, int):
        return (
            False,
            f"Parameter '{param_name}' must be integer, got {type(value).__name__}",
        )

    elif expected_type == "number" and not isinstance(value, (int, float)):
        return (
            False,
            f"Parameter '{param_name}' must be number, got {type(value).__name__}",
        )

    elif expected_type == "boolean" and not isinstance(value, bool):
        return (
            False,
            f"Parameter '{param_name}' must be boolean, got {type(value).__name__}",
        )

    elif expected_type == "array" and not isinstance(value, list):
        return (
            False,
            f"Parameter '{param_name}' must be array, got {type(value).__name__}",
        )

    elif expected_type == "object" and not isinstance(value, dict):
        return (
            False,
            f"Parameter '{param_name}' must be object, got {type(value).__name__}",
        )

    return (True, None)


class ToolExecutionError(Exception):
    """Raised when tool execution fails with user-friendly message."""

    def __init__(
        self, tool_name: str, message: str, original_error: Exception | None = None
    ):
        """Initialize tool execution error.

        Args:
            tool_name: Name of the tool that failed.
            message: User-friendly error message.
            original_error: Original exception (for debugging).
        """
        super().__init__(message)
        self.tool_name = tool_name
        self.original_error = original_error
