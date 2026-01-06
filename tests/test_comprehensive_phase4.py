"""Comprehensive tests for Phase 4 - Agent Orchestration."""

import os

import pytest

from agent_tools import Agent
from agent_tools.schema import generate_schema


def test_agent_with_multiple_tools():
    """Test agent initialization with multiple tools."""

    def get_weather(city: str, units: str = "celsius") -> dict:
        """Get current weather for a city.

        Args:
            city: The name of the city.
            units: Temperature units (celsius or fahrenheit).

        Returns:
            Dictionary with temperature, conditions, and humidity.
        """
        return {
            "city": city,
            "temperature": 22,
            "conditions": "partly cloudy",
            "humidity": 65,
        }

    def calculate_sum(numbers: list[int]) -> int:
        """Calculate the sum of a list of numbers.

        Args:
            numbers: List of integers to sum.

        Returns:
            Sum of all numbers.
        """
        return sum(numbers)

    def convert_temperature(temp: float, from_unit: str, to_unit: str) -> float:
        """Convert temperature between different units.

        Args:
            temp: Temperature value.
            from_unit: Source unit (celsius/fahrenheit).
            to_unit: Target unit (celsius/fahrenheit).

        Returns:
            Converted temperature value.
        """
        if from_unit == "celsius" and to_unit == "fahrenheit":
            return (temp * 9 / 5) + 32
        elif from_unit == "fahrenheit" and to_unit == "celsius":
            return (temp - 32) * 5 / 9
        else:
            return temp

    tools = [
        generate_schema(get_weather),
        generate_schema(calculate_sum),
        generate_schema(convert_temperature),
    ]

    agent = Agent(tools=tools)

    # Verify agent has all tools
    assert len(agent.tools) == 3
    assert "get_weather" in agent.tools
    assert "calculate_sum" in agent.tools
    assert "convert_temperature" in agent.tools


def test_agent_system_prompt_mentions_search():
    """Test that agent system prompt mentions search_tools."""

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

    assert "search_tools" in agent.system_prompt.lower()
    assert "discover" in agent.system_prompt.lower() or "search" in agent.system_prompt.lower()


def test_agent_custom_system_prompt():
    """Test agent with custom system prompt."""

    def dummy_tool(x: int) -> int:
        """Dummy tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    custom_prompt = "You are a specialized weather assistant."
    tools = [generate_schema(dummy_tool)]
    agent = Agent(tools=tools, system_prompt=custom_prompt)

    assert agent.system_prompt == custom_prompt
    assert agent.messages[0]["content"] == custom_prompt


def test_agent_message_history_tracking():
    """Test that agent properly tracks message history."""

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

    # Initially should have only system prompt
    assert len(agent.messages) == 1
    assert agent.messages[0]["role"] == "system"


def test_agent_tool_search_within_agent_tools():
    """Test that search_tools searches within agent's tools only."""

    def tool_a(x: int) -> int:
        """Tool A.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    def tool_b(y: str) -> str:
        """Tool B.

        Args:
            y: A string.

        Returns:
            The string.
        """
        return y

    tools = [generate_schema(tool_a), generate_schema(tool_b)]
    agent = Agent(tools=tools)

    # Execute search within agent's tools
    result = agent.executor.execute_tool_call("search_tools", {"query": "", "detail_level": "names"})

    # Should find exactly the 2 tools we passed to agent
    assert isinstance(result, list)
    assert len(result) == 2
    tool_names = [r["name"] for r in result]
    assert "tool_a" in tool_names
    assert "tool_b" in tool_names


@pytest.mark.skipif(not os.getenv("MISTRAL_API_KEY"), reason="MISTRAL_API_KEY not set")
def test_agent_live_simple_calculation():
    """Test agent with live API for simple calculation."""

    def multiply(a: int, b: int) -> int:
        """Multiply two numbers.

        Args:
            a: First number.
            b: Second number.

        Returns:
            Product of a and b.
        """
        return a * b

    tools = [generate_schema(multiply)]
    agent = Agent(tools=tools)

    response = agent.run("What is 6 times 7?")

    # Agent should calculate correctly
    assert "42" in response


@pytest.mark.skipif(not os.getenv("MISTRAL_API_KEY"), reason="MISTRAL_API_KEY not set")
def test_agent_live_weather_query():
    """Test agent with live API for weather query."""

    def get_weather(city: str) -> dict:
        """Get current weather for a city.

        Args:
            city: The name of the city.

        Returns:
            Dictionary with weather information.
        """
        return {
            "city": city,
            "temperature": 25,
            "conditions": "sunny",
            "humidity": 60,
        }

    tools = [generate_schema(get_weather)]
    agent = Agent(tools=tools)

    response = agent.run("What's the weather in London?")

    # Agent should use the tool and return weather info
    assert "25" in response or "sunny" in response.lower()


def test_agent_disclosed_tools_tracking():
    """Test that agent tracks disclosed tools correctly."""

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
        {
            "name": "dummy_tool",
            "description": "Dummy tool",
            "parameters": {"type": "object"},
        }
    ]

    agent._handle_search_results(search_results)

    # Tool should be tracked as disclosed
    assert "dummy_tool" in agent.disclosed_tools
