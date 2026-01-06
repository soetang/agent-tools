"""Tests for tool search functionality."""

from agent_tools import DetailLevel, search_tools, tool


def test_search_tools_empty_query_returns_all():
    """Test that empty query returns all tools."""

    @tool
    def tool1(x: int) -> int:
        """First tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    @tool
    def tool2(x: int) -> int:
        """Second tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    results = search_tools("", DetailLevel.NAMES)
    assert len(results) == 2


def test_search_tools_filters_by_name():
    """Test that search filters by tool name."""

    @tool
    def get_weather(city: str) -> dict:
        """Get weather.

        Args:
            city: City name.

        Returns:
            Weather data.
        """
        return {}

    @tool
    def get_time() -> str:
        """Get time.

        Returns:
            Current time.
        """
        return ""

    results = search_tools("weather", DetailLevel.NAMES)
    assert len(results) == 1
    assert results[0]["name"] == "get_weather"


def test_search_tools_filters_by_description():
    """Test that search filters by description."""

    @tool
    def func1(x: int) -> int:
        """This function handles temperature calculations.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    @tool
    def func2(x: int) -> int:
        """This function processes data.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    results = search_tools("temperature", DetailLevel.NAMES)
    assert len(results) == 1
    assert results[0]["name"] == "func1"


def test_search_tools_detail_levels():
    """Test different detail levels."""

    @tool
    def example(x: int) -> int:
        """Example tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    # Names only
    names = search_tools("", DetailLevel.NAMES)
    assert "name" in names[0]
    assert "description" not in names[0]
    assert "parameters" not in names[0]

    # Descriptions
    descriptions = search_tools("", DetailLevel.DESCRIPTIONS)
    assert "name" in descriptions[0]
    assert "description" in descriptions[0]
    assert "parameters" not in descriptions[0]

    # Full
    full = search_tools("", DetailLevel.FULL)
    assert "name" in full[0]
    assert "description" in full[0]
    assert "parameters" in full[0]


def test_search_tools_regex_pattern():
    """Test regex pattern matching."""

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
    assert len(results) == 2
    assert all(tool["name"].startswith("get") for tool in results)


def test_search_tools_case_insensitive():
    """Test that search is case insensitive."""

    @tool
    def WeatherAPI(city: str) -> dict:
        """Weather API tool.

        Args:
            city: City name.

        Returns:
            Weather data.
        """
        return {}

    results = search_tools("weather", DetailLevel.NAMES)
    assert len(results) == 1
    assert results[0]["name"] == "WeatherAPI"


def test_search_tools_with_string_detail_level():
    """Test that detail_level can be passed as string."""

    @tool
    def test_tool(x: int) -> int:
        """Test tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    # Should accept string values
    names = search_tools("", "names")
    assert "name" in names[0]
    assert "description" not in names[0]

    descriptions = search_tools("", "descriptions")
    assert "name" in descriptions[0]
    assert "description" in descriptions[0]

    full = search_tools("", "full")
    assert "name" in full[0]
    assert "parameters" in full[0]
