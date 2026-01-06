"""Example: Weather agent with progressive tool disclosure."""

from agent_tools import Agent, tool


@tool
def get_weather(city: str, units: str = "celsius") -> dict:
    """Get current weather for a city.

    Args:
        city: The name of the city.
        units: Temperature units (celsius or fahrenheit).

    Returns:
        Dictionary with temperature, conditions, and humidity.
    """
    # Mock implementation
    return {
        "city": city,
        "temperature": 20 if units == "celsius" else 68,
        "conditions": "sunny",
        "humidity": 65,
        "units": units,
    }


@tool
def get_forecast(city: str, days: int = 3) -> list[dict]:
    """Get weather forecast for a city.

    Args:
        city: The name of the city.
        days: Number of days to forecast (1-7).

    Returns:
        List of daily forecasts.
    """
    # Mock implementation
    return [{"day": i + 1, "temp": 20 + i, "conditions": "sunny"} for i in range(days)]


@tool
def convert_temperature(temp: float, from_unit: str, to_unit: str) -> float:
    """Convert temperature between units.

    Args:
        temp: Temperature value.
        from_unit: Source unit (celsius or fahrenheit).
        to_unit: Target unit (celsius or fahrenheit).

    Returns:
        Converted temperature.
    """
    if from_unit == "celsius" and to_unit == "fahrenheit":
        return (temp * 9 / 5) + 32
    elif from_unit == "fahrenheit" and to_unit == "celsius":
        return (temp - 32) * 5 / 9
    else:
        return temp


def main():
    """Run weather agent demo."""
    # @tool decorator now returns ToolMetadata objects directly
    # Collect all tool metadata
    tools = [
        get_weather,  # These are now ToolMetadata objects
        get_forecast,
        convert_temperature,
    ]

    # Create agent
    agent = Agent(tools=tools)

    # Example queries
    queries = [
        "What's the weather in Paris?",
        "Can you get me a 5-day forecast for Tokyo?",
        "Convert 25 celsius to fahrenheit",
    ]

    for query in queries:
        print(f"\n{'=' * 60}")
        print(f"User: {query}")
        print(f"{'=' * 60}")

        response = agent.run(query)
        print(f"Agent: {response}")


if __name__ == "__main__":
    main()
