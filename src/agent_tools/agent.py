"""Main Agent class for progressive tool disclosure."""

import json
from typing import Any

from agent_tools.executor import ToolExecutor, format_tool_result
from agent_tools.mistral_client import MistralClient
from agent_tools.search import (
    DetailLevel,
    SearchFunction,
    _search_in_tools,
    create_search_tool_definition,
)
from agent_tools.tool import ToolMetadata
from agent_tools.validation import ToolExecutionError


class Agent:
    """AI agent with progressive tool disclosure.

    The agent starts with only the search_tools function available in its
    system prompt. It discovers other tools on-demand during conversation.
    """

    def __init__(
        self,
        tools: list[ToolMetadata],
        model: str = "mistral-large-latest",
        api_key: str | None = None,
        search_fn: SearchFunction | None = None,
        system_prompt: str | None = None,
    ):
        """Initialize agent with progressive tool disclosure.

        Args:
            tools: List of tools available to the agent.
            model: Mistral model identifier.
            api_key: Mistral API key. If not provided, reads from MISTRAL_API_KEY env var.
            search_fn: Custom search function (defaults to closure over agent's tools).
            system_prompt: Custom system prompt (optional).
        """
        self.client = MistralClient(model=model, api_key=api_key)
        self.tools = {tool.name: tool for tool in tools}
        self.executor = ToolExecutor(self.tools)
        
        # Create closure-based search function if no custom function provided
        if search_fn is None:
            tools_list = list(self.tools.values())
            
            def default_search_fn(
                query: str = "", detail_level: DetailLevel | str = DetailLevel.DESCRIPTIONS
            ) -> list[dict[str, Any]]:
                """Search function with captured tools list."""
                return _search_in_tools(tools_list, query, detail_level)
            
            self.search_fn = default_search_fn
        else:
            self.search_fn = search_fn

        # Build initial system prompt with ONLY search_tools
        self.system_prompt = system_prompt or self._build_system_prompt()

        # Track conversation history
        self.messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.system_prompt}
        ]

        # Track which tools have been disclosed to the agent
        self.disclosed_tools: set[str] = set()

    def _build_system_prompt(self) -> str:
        """Build the initial system prompt with progressive disclosure instructions.

        Returns:
            System prompt string.
        """
        return (
            "You are a helpful AI agent with access to tools. "
            "To discover available tools, use the search_tools function first. "
            "Search with keywords related to your task (e.g., 'weather', 'time', 'calculate'). "
            "Once you find relevant tools, you can call them to complete the user's request. "
            "\n\n"
            "Important: Always search for tools before attempting to use them. "
            "The search_tools function is your primary way to discover capabilities."
        )

    def run(self, user_message: str, max_turns: int = 10) -> str:
        """Run agent with a user message and return final response.

        Args:
            user_message: The user's input message.
            max_turns: Maximum conversation turns to prevent infinite loops.

        Returns:
            The agent's final response.
        """
        # Add user message
        self.messages.append({"role": "user", "content": user_message})

        # Conversation loop
        for turn in range(max_turns):
            # Get agent response with only search_tools initially
            response = self.client.chat(
                messages=self.messages,
                tools=[create_search_tool_definition(self.search_fn)],
            )

            # Extract message from response
            choice = response.choices[0]
            message = choice.message

            # Add assistant message to history
            self.messages.append(
                {
                    "role": "assistant",
                    "content": message.content or "",
                    "tool_calls": (
                        message.tool_calls if hasattr(message, "tool_calls") else None
                    ),
                }
            )

            # Check if agent wants to call tools
            if hasattr(message, "tool_calls") and message.tool_calls:
                # Execute each tool call
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = tool_call.function.arguments

                    # Parse arguments if they're a JSON string
                    if isinstance(tool_args, str):
                        tool_args = json.loads(tool_args)

                    try:
                        # Execute tool
                        result = self.executor.execute_tool_call(tool_name, tool_args)

                        # Format result
                        formatted_result = format_tool_result(tool_name, result)

                        # If this was search_tools, disclose found tools
                        if tool_name == "search_tools":
                            self._handle_search_results(result)

                        # Add tool result to conversation
                        self.messages.append(
                            {
                                "role": "tool",
                                "name": tool_name,
                                "content": formatted_result,
                                "tool_call_id": tool_call.id,
                            }
                        )

                    except ToolExecutionError as e:
                        # User-friendly error - pass to agent
                        self.messages.append(
                            {
                                "role": "tool",
                                "name": tool_name,
                                "content": str(e),
                                "tool_call_id": tool_call.id,
                            }
                        )

                    except Exception as e:
                        # Unexpected error - still try to be helpful
                        error_msg = (
                            f"Unexpected error executing {tool_name}: {str(e)}. "
                            "Please try rephrasing your request."
                        )
                        self.messages.append(
                            {
                                "role": "tool",
                                "name": tool_name,
                                "content": error_msg,
                                "tool_call_id": tool_call.id,
                            }
                        )

                # Continue conversation loop (agent will respond to tool results)
                continue

            # No tool calls, agent has final response
            return message.content or ""

        # Max turns reached
        return "I apologize, but I've reached my maximum processing limit for this request."

    def _handle_search_results(self, search_results: list[dict[str, Any]]) -> None:
        """Handle search results by tracking disclosed tools.

        When agent searches for tools, we track which tools have been disclosed
        so we can include them in future requests.

        Args:
            search_results: Results from search_tools call.
        """
        for tool_info in search_results:
            tool_name = tool_info.get("name")
            if tool_name and "parameters" in tool_info:
                # Tool was disclosed with full schema
                self.disclosed_tools.add(tool_name)
