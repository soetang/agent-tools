"""Tests for Agent class."""

import os

import pytest

from agent_tools import Agent
from agent_tools.schema import generate_schema


def test_agent_initialization():
    """Test agent initialization with default parameters."""

    def dummy_tool(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [generate_schema(dummy_tool)]
    agent = Agent(tools=tools)

    assert agent.client is not None
    assert agent.executor is not None
    assert agent.search_fn is not None
    assert len(agent.messages) == 1  # System prompt
    assert agent.messages[0]["role"] == "system"
    assert "search_tools" in agent.messages[0]["content"]


def test_agent_custom_system_prompt():
    """Test agent initialization with custom system prompt."""
    custom_prompt = "You are a custom agent."

    def dummy_tool(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [generate_schema(dummy_tool)]
    agent = Agent(tools=tools, system_prompt=custom_prompt)

    assert agent.system_prompt == custom_prompt
    assert agent.messages[0]["content"] == custom_prompt


def test_agent_default_system_prompt():
    """Test that default system prompt mentions search_tools."""

    def dummy_tool(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [generate_schema(dummy_tool)]
    agent = Agent(tools=tools)

    system_prompt = agent.system_prompt
    assert "search_tools" in system_prompt.lower()
    assert "discover" in system_prompt.lower()
    assert "tools" in system_prompt.lower()


def test_agent_track_disclosed_tools():
    """Test that agent tracks disclosed tools."""

    def dummy_tool(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [generate_schema(dummy_tool)]
    agent = Agent(tools=tools)

    # Simulate search results with full schema
    search_results = [
        {"name": "tool1", "description": "Tool 1", "parameters": {"type": "object"}},
        {"name": "tool2", "description": "Tool 2", "parameters": {"type": "object"}},
    ]

    agent._handle_search_results(search_results)

    assert "tool1" in agent.disclosed_tools
    assert "tool2" in agent.disclosed_tools


def test_agent_ignore_partial_disclosures():
    """Test that agent only tracks tools disclosed with full schema."""

    def dummy_tool(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [generate_schema(dummy_tool)]
    agent = Agent(tools=tools)

    # Simulate search results without parameters (names or descriptions only)
    search_results = [
        {"name": "tool1"},
        {"name": "tool2", "description": "Tool 2"},
    ]

    agent._handle_search_results(search_results)

    # Should not track tools without full schema
    assert "tool1" not in agent.disclosed_tools
    assert "tool2" not in agent.disclosed_tools


@pytest.mark.skipif(not os.getenv("MISTRAL_API_KEY"), reason="MISTRAL_API_KEY not set")
def test_agent_simple_query():
    """Test agent with a simple query (requires API key)."""

    def add_numbers(a: int, b: int) -> int:
        """Add two numbers together.

        Args:
            a: First number.
            b: Second number.

        Returns:
            Sum of the two numbers.
        """
        return a + b

    tools = [generate_schema(add_numbers)]
    agent = Agent(tools=tools)

    response = agent.run("What is 5 plus 3?")

    # Agent should have discovered and used the add_numbers tool
    assert "8" in response


def test_agent_message_history():
    """Test that agent maintains message history."""

    def dummy_tool(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [generate_schema(dummy_tool)]
    agent = Agent(tools=tools)

    # Initially should have system prompt
    assert len(agent.messages) == 1
    assert agent.messages[0]["role"] == "system"
