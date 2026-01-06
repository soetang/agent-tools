"""Comprehensive tests for Phase 2 - Tool Search Functionality."""

from agent_tools import DetailLevel, tool, search_tools


def test_search_all_tools_empty_query():
    """Test that empty query returns all tools."""

    def get_weather(city: str, units: str = "celsius") -> dict:
        """Get current weather for a city.

        Args:
            city: The name of the city.
            units: Temperature units (celsius or fahrenheit).

        Returns:
            Dictionary with temperature, conditions, and humidity.
        """
        return {}

    def get_forecast(city: str, days: int = 3) -> list:
        """Get weather forecast for multiple days.

        Args:
            city: The name of the city.
            days: Number of days to forecast.

        Returns:
            List of daily forecasts.
        """
        return []

    # Create tool metadata
    weather_tool = tool(get_weather)
    forecast_tool = tool(get_forecast)
    
    # Create list of tools to search
    all_tools = [weather_tool, forecast_tool]

    results = search_tools(all_tools, "", DetailLevel.NAMES)

    # Should have exactly the 2 tools we created
    assert len(results) == 2
    tool_names = [r["name"] for r in results]
    assert "get_weather" in tool_names
    assert "get_forecast" in tool_names


def test_search_by_keyword_in_name():
    """Test search by keyword in tool name."""

    def get_weather(city: str) -> dict:
        """Get current weather."""
        return {}

    def get_forecast(city: str) -> list:
        """Get weather forecast."""
        return []

    def calculate_distance(a: str, b: str) -> float:
        """Calculate distance between locations."""
        return 0.0

    tools = [tool(get_weather), tool(get_forecast), tool(calculate_distance)]

    # Search for "weather" should find weather-related tools
    results = search_tools(tools, "weather", DetailLevel.NAMES)
    tool_names = [r["name"] for r in results]
    assert "get_weather" in tool_names
    assert "get_forecast" in tool_names
    assert "calculate_distance" not in tool_names


def test_search_by_keyword_in_description():
    """Test search by keyword in tool description."""

    def get_weather(city: str) -> dict:
        """Get current weather for a city."""
        return {}

    def get_time(city: str) -> str:
        """Get current time for a city."""
        return ""

    def calculate_distance(a: str, b: str) -> float:
        """Calculate distance between locations."""
        return 0.0

    tools = [tool(get_weather), tool(get_time), tool(calculate_distance)]

    # Search for "current" should find tools with "current" in description
    results = search_tools(tools, "current", DetailLevel.NAMES)
    tool_names = [r["name"] for r in results]
    assert "get_weather" in tool_names
    assert "get_time" in tool_names
    assert "calculate_distance" not in tool_names


def test_search_detail_levels():
    """Test different detail levels in search results."""

    def test_tool(x: int) -> str:
        """A test tool for detail level testing."""
        return str(x)

    tools = [tool(test_tool)]

    # Test NAMES level
    results = search_tools(tools, "", DetailLevel.NAMES)
    assert len(results) == 1
    assert "name" in results[0]
    assert "description" not in results[0]
    assert "parameters" not in results[0]

    # Test DESCRIPTIONS level
    results = search_tools(tools, "", DetailLevel.DESCRIPTIONS)
    assert len(results) == 1
    assert "name" in results[0]
    assert "description" in results[0]
    assert "parameters" not in results[0]

    # Test FULL level
    results = search_tools(tools, "", DetailLevel.FULL)
    assert len(results) == 1
    assert "name" in results[0]
    assert "description" in results[0]
    assert "parameters" in results[0]
    assert "properties" in results[0]["parameters"]


def test_search_case_insensitive():
    """Test that search is case insensitive."""

    def get_weather(city: str) -> dict:
        """Get current weather."""
        return {}

    def get_forecast(city: str) -> list:
        """Get weather forecast."""
        return []

    tools = [tool(get_weather), tool(get_forecast)]

    # Case insensitive search
    results_upper = search_tools(tools, "WEATHER", DetailLevel.NAMES)
    results_lower = search_tools(tools, "weather", DetailLevel.NAMES)
    results_mixed = search_tools(tools, "WeAtHeR", DetailLevel.NAMES)

    for results in [results_upper, results_lower, results_mixed]:
        tool_names = [r["name"] for r in results]
        assert "get_weather" in tool_names
        assert "get_forecast" in tool_names


def test_search_regex_patterns():
    """Test search with regex patterns."""

    def get_weather(city: str) -> dict:
        """Get current weather."""
        return {}

    def get_forecast(city: str) -> list:
        """Get weather forecast."""
        return []

    def calculate_distance(a: str, b: str) -> float:
        """Calculate distance."""
        return 0.0

    tools = [tool(get_weather), tool(get_forecast), tool(calculate_distance)]

    # Regex pattern to find tools starting with "get_"
    results = search_tools(tools, "^get_", DetailLevel.NAMES)
    tool_names = [r["name"] for r in results]
    assert "get_weather" in tool_names
    assert "get_forecast" in tool_names
    assert "calculate_distance" not in tool_names
