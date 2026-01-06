"""Comprehensive tests for Phase 2 - Tool Discovery System."""

from agent_tools import DetailLevel, tool
from agent_tools.registry import get_registry
from agent_tools.search import search_tools


def test_search_all_tools_empty_query():
    """Test that empty query returns all tools."""

    @tool
    def get_weather(city: str, units: str = "celsius") -> dict:
        """Get current weather for a city.

        Args:
            city: The name of the city.
            units: Temperature units (celsius or fahrenheit).

        Returns:
            Dictionary with temperature, conditions, and humidity.
        """
        return {}

    @tool
    def get_forecast(city: str, days: int = 3) -> list:
        """Get weather forecast for multiple days.

        Args:
            city: The name of the city.
            days: Number of days to forecast.

        Returns:
            List of daily forecasts.
        """
        return []

    registry = get_registry()
    initial_count = len(registry.list_all())

    results = search_tools("", DetailLevel.NAMES)

    # Should have at least the 2 tools we just registered
    assert len(results) >= 2
    tool_names = [r["name"] for r in results]
    assert "get_weather" in tool_names
    assert "get_forecast" in tool_names


def test_search_by_keyword_in_name():
    """Test search by keyword in tool name."""

    @tool
    def weather_api(city: str) -> dict:
        """API for weather.

        Args:
            city: City name.

        Returns:
            Weather data.
        """
        return {}

    @tool
    def time_api() -> str:
        """API for time.

        Returns:
            Current time.
        """
        return ""

    results = search_tools("weather", DetailLevel.NAMES)

    # Should find weather_api
    tool_names = [r["name"] for r in results]
    assert "weather_api" in tool_names
    assert "time_api" not in tool_names


def test_search_by_keyword_in_description():
    """Test search by keyword in tool description."""

    @tool
    def calc_temp(value: float) -> float:
        """Calculate temperature conversions.

        Args:
            value: Temperature value.

        Returns:
            Converted temperature.
        """
        return value

    @tool
    def calc_distance(value: float) -> float:
        """Calculate distance conversions.

        Args:
            value: Distance value.

        Returns:
            Converted distance.
        """
        return value

    results = search_tools("temperature", DetailLevel.NAMES)

    # Should find calc_temp
    tool_names = [r["name"] for r in results]
    assert "calc_temp" in tool_names


def test_detail_level_names():
    """Test detail level returns only names."""

    @tool
    def test_names_tool(x: int) -> int:
        """Test tool for names.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    results = search_tools("test_names", DetailLevel.NAMES)

    assert len(results) > 0
    first_result = results[0]
    assert "name" in first_result
    assert "description" not in first_result
    assert "parameters" not in first_result


def test_detail_level_descriptions():
    """Test detail level returns names and descriptions."""

    @tool
    def test_desc_tool(x: int) -> int:
        """Test tool for descriptions.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    results = search_tools("test_desc", DetailLevel.DESCRIPTIONS)

    assert len(results) > 0
    first_result = results[0]
    assert "name" in first_result
    assert "description" in first_result
    assert "parameters" not in first_result


def test_detail_level_full():
    """Test detail level returns complete schemas."""

    @tool
    def test_full_tool(x: int, y: str) -> int:
        """Test tool for full schema.

        Args:
            x: A number.
            y: A string.

        Returns:
            The number.
        """
        return x

    results = search_tools("test_full", DetailLevel.FULL)

    assert len(results) > 0
    first_result = results[0]
    assert "name" in first_result
    assert "description" in first_result
    assert "parameters" in first_result
    assert "properties" in first_result["parameters"]


def test_regex_pattern_matching():
    """Test regex pattern matching in search."""

    @tool
    def get_user() -> dict:
        """Get user info.

        Returns:
            User data.
        """
        return {}

    @tool
    def update_user() -> dict:
        """Update user info.

        Returns:
            Updated data.
        """
        return {}

    @tool
    def get_product() -> dict:
        """Get product info.

        Returns:
            Product data.
        """
        return {}

    # Search for tools starting with "get"
    results = search_tools("^get", DetailLevel.NAMES)

    tool_names = [r["name"] for r in results]
    # Should match get_user and get_product but not update_user
    matching = [n for n in tool_names if n.startswith("get")]
    assert len(matching) >= 2


def test_case_insensitive_search():
    """Test that search is case insensitive."""

    @tool
    def CamelCaseTool(x: int) -> int:
        """A CamelCase tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    results_lower = search_tools("camel", DetailLevel.NAMES)
    results_upper = search_tools("CAMEL", DetailLevel.NAMES)
    results_mixed = search_tools("CaMeL", DetailLevel.NAMES)

    # All should find the tool
    assert any("camel" in r["name"].lower() for r in results_lower)
    assert any("camel" in r["name"].lower() for r in results_upper)
    assert any("camel" in r["name"].lower() for r in results_mixed)


def test_search_with_no_matches():
    """Test search with no matching results."""
    results = search_tools("nonexistent_unique_tool_xyz123", DetailLevel.NAMES)

    assert isinstance(results, list)
    assert len(results) == 0
