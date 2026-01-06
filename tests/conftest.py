"""Pytest configuration and fixtures."""

import pytest

from agent_tools.registry import get_registry


@pytest.fixture(autouse=True)
def clear_registry():
    """Clear the global registry before each test."""
    get_registry().clear()
    yield
    get_registry().clear()
