"""Progressive tool disclosure for AI agents."""

from agent_tools.agent import Agent
from agent_tools.executor import ToolExecutor, format_tool_result
from agent_tools.mistral_client import MistralClient
from agent_tools.schema import generate_schema
from agent_tools.search import DetailLevel, SearchFunction, search_tools
from agent_tools.tool import ToolMetadata, tool

__all__ = [
    "tool",
    "ToolMetadata",
    "generate_schema",
    "search_tools",
    "DetailLevel",
    "SearchFunction",
    "MistralClient",
    "ToolExecutor",
    "format_tool_result",
    "Agent",
]


def main() -> None:
    print("Hello from agent-tools!")
