"""JSON schema generation from Python type hints and docstrings."""

import inspect
from typing import Any, get_args, get_origin, get_type_hints

from agent_tools.tool import ToolMetadata


def generate_schema(func) -> ToolMetadata:
    """Generate JSON schema from function signature and docstring.

    The full docstring is used as the tool description without parsing.
    Individual parameter descriptions are not extracted.

    Args:
        func: The function to generate schema for.

    Returns:
        ToolMetadata with complete schema information.

    Raises:
        ValueError: If function lacks proper type hints or docstring.
    """
    # Extract function signature
    sig = inspect.signature(func)
    type_hints = get_type_hints(func)

    # Get full docstring as description
    docstring = inspect.getdoc(func)
    if not docstring:
        raise ValueError(f"Function {func.__name__} must have a docstring")

    # Build parameter schema
    parameters: dict[str, Any] = {
        "type": "object",
        "properties": {},
        "required": [],
    }

    for param_name, param in sig.parameters.items():
        if param_name == "self":
            continue

        param_type = type_hints.get(param_name)
        if param_type is None:
            raise ValueError(
                f"Parameter '{param_name}' in {func.__name__} must have type hint"
            )

        # Generate JSON schema for this parameter type
        param_schema = _type_to_json_schema(param_type)

        parameters["properties"][param_name] = param_schema

        # Mark as required if no default value
        if param.default == inspect.Parameter.empty:
            parameters["required"].append(param_name)

    return ToolMetadata(
        name=func.__name__,
        description=docstring,
        parameters=parameters,
        function=func,
        return_type=type_hints.get("return"),
    )


def _type_to_json_schema(python_type: Any) -> dict[str, Any]:
    """Convert Python type hint to JSON schema.

    Args:
        python_type: The Python type to convert.

    Returns:
        JSON schema dictionary.
    """
    origin = get_origin(python_type)
    args = get_args(python_type)

    # Handle Optional[T] or T | None
    if origin is type(None) | type or (origin is None and args and type(None) in args):
        # Extract non-None type
        non_none_types = [t for t in args if t is not type(None)]
        if non_none_types:
            schema = _type_to_json_schema(non_none_types[0])
            schema["nullable"] = True
            return schema

    # Handle list[T]
    if origin is list:
        item_type = args[0] if args else Any
        return {
            "type": "array",
            "items": _type_to_json_schema(item_type),
        }

    # Handle dict[K, V]
    if origin is dict:
        return {"type": "object"}

    # Handle basic types
    type_mapping = {
        str: {"type": "string"},
        int: {"type": "integer"},
        float: {"type": "number"},
        bool: {"type": "boolean"},
    }

    if python_type in type_mapping:
        return type_mapping[python_type]

    # Handle Pydantic models
    if hasattr(python_type, "model_json_schema"):
        return python_type.model_json_schema()

    # Default to object for unknown types
    return {"type": "object"}
