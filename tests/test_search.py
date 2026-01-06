"""Tests for tool search functionality."""

from agent_tools import DetailLevel, search_tools, tool


def test_search_tools_empty_query_returns_all():
    """Test that empty query returns all tools."""

    def tool1(x: int) -> int:
        """First tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    def tool2(x: int) -> int:
        """Second tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    # Create tool metadata
    tool1_meta = tool(tool1)
    tool2_meta = tool(tool2)
    
    # Search with tools list
    results = search_tools([tool1_meta, tool2_meta], "", DetailLevel.NAMES)
    assert len(results) == 2


def test_search_tools_filters_by_name():
    """Test that search filters by tool name."""

    def get_weather(city: str) -> dict:
        """Get weather.

        Args:
            city: City name.

        Returns:
            Weather data.
        """
        return {}

    def get_time() -> str:
        """Get time.

        Returns:
            Current time.
        """
        return ""

    tools = [tool(get_weather), tool(get_time)]
    results = search_tools(tools, "weather", DetailLevel.NAMES)
    assert len(results) == 1
    assert results[0]["name"] == "get_weather"


def test_search_tools_filters_by_description():
    """Test that search filters by description."""

    def func1(x: int) -> int:
        """This function handles temperature calculations.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    def func2(x: int) -> int:
        """This function processes data.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [tool(func1), tool(func2)]
    results = search_tools(tools, "temperature", DetailLevel.NAMES)
    assert len(results) == 1
    assert results[0]["name"] == "func1"


def test_search_tools_detail_levels():
    """Test different detail levels."""

    def example(x: int) -> int:
        """Example tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [tool(example)]

    # Names only
    names = search_tools(tools, "", DetailLevel.NAMES)
    assert "name" in names[0]
    assert "description" not in names[0]
    assert "parameters" not in names[0]

    # Descriptions
    descriptions = search_tools(tools, "", DetailLevel.DESCRIPTIONS)
    assert "name" in descriptions[0]
    assert "description" in descriptions[0]
    assert "parameters" not in descriptions[0]

    # Full
    full = search_tools(tools, "", DetailLevel.FULL)
    assert "name" in full[0]
    assert "description" in full[0]
    assert "parameters" in full[0]


def test_search_tools_regex_pattern():
    """Test regex pattern matching."""

    def get_user() -> dict:
        """Get user info.

        Returns:
            User data.
        """
        return {}

    def update_user() -> dict:
        """Update user info.

        Returns:
            Updated data.
        """
        return {}

    def get_product() -> dict:
        """Get product info.

        Returns:
            Product data.
        """
        return {}

    tools = [tool(get_user), tool(update_user), tool(get_product)]

    # Search for tools starting with "get"
    results = search_tools(tools, "^get", DetailLevel.NAMES)
    assert len(results) == 2
    assert all(tool["name"].startswith("get") for tool in results)


def test_search_tools_case_insensitive():
    """Test that search is case insensitive."""

    def WeatherAPI(city: str) -> dict:
        """Weather API tool.

        Args:
            city: City name.

        Returns:
            Weather data.
        """
        return {}

    tools = [tool(WeatherAPI)]
    results = search_tools(tools, "weather", DetailLevel.NAMES)
    assert len(results) == 1
    assert results[0]["name"] == "WeatherAPI"


def test_search_tools_with_string_detail_level():
    """Test that detail_level can be passed as string."""

    def test_tool(x: int) -> int:
        """Test tool.

        Args:
            x: A number.

        Returns:
            The number.
        """
        return x

    tools = [tool(test_tool)]

    # Should accept string values
    names = search_tools(tools, "", "names")
    assert "name" in names[0]
    assert "description" not in names[0]

    descriptions = search_tools(tools, "", "descriptions")
    assert "name" in descriptions[0]
    assert "description" in descriptions[0]

    full = search_tools(tools, "", "full")
    assert "name" in full[0]
    assert "parameters" in full[0]
