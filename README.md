# Agent Tools - Progressive Tool Disclosure

A Python library for building AI agents with progressive tool disclosure. Instead of loading all tools upfront, agents discover tools on-demand, reducing token consumption by 85%+ and enabling scalability to 100+ tools.

## Features

- 🎯 **Progressive Disclosure**: Only load tool definitions when needed
- 🔍 **Smart Discovery**: Agents search for tools with keyword/regex matching
- ⚡ **Type-Safe**: Automatic JSON schema generation from Python type hints
- 🛠️ **Simple API**: Just add `@tool` decorator to your functions
- 📝 **Clear Errors**: User-friendly validation and error messages
- 🤖 **Mistral Integration**: Built-in support for Mistral API

## Installation

```bash
pip install agent-tools
```

Or with uv:

```bash
uv add agent-tools
```

## Quick Start

```python
from agent_tools import Agent
from agent_tools.schema import generate_schema

# Define tools as regular functions
def get_weather(city: str, units: str = "celsius") -> dict:
    """Get current weather for a city.
    
    Args:
        city: The name of the city.
        units: Temperature units (celsius or fahrenheit).
    
    Returns:
        Dictionary with temperature, conditions, and humidity.
    """
    return {"temp": 20, "conditions": "sunny", "humidity": 65}

# Create agent with tools
# API key is read from MISTRAL_API_KEY environment variable
agent = Agent(tools=[generate_schema(get_weather)])

# Agent discovers and uses tools automatically
response = agent.run("What's the weather in Paris?")
print(response)
```

## How It Works

1. **Tool Definition**: Define tools as regular Python functions with type hints and docstrings
2. **Schema Generation**: Generate schemas automatically with `generate_schema()`
3. **Progressive Disclosure**: Agent starts with only `search_tools` in context
4. **Discovery**: Agent searches for relevant tools when needed
5. **Execution**: Agent calls tools with validated parameters
6. **Results**: Tool results fed back to agent for final response

## Why Progressive Disclosure?

Traditional approach: Load all N tools in system prompt = N × 500 tokens
Progressive disclosure: Load only search_tools initially = ~200 tokens
**Token savings: ~85% for 10+ tools**

This enables:
- Scaling to 100+ tools without context explosion
- Faster response times (less tokens to process)
- More efficient token usage (only load what's needed)

## Advanced Usage

### Custom Search Function

```python
from agent_tools import Agent, SearchFunction

def custom_search(query: str, detail_level: str) -> list[dict]:
    # Your custom search logic
    pass

agent = Agent(api_key=api_key, search_fn=custom_search)
```

### Custom System Prompt

```python
agent = Agent(
    api_key=api_key,
    system_prompt="You are a specialized agent for weather queries."
)
```

### Tool Discovery Levels

```python
from agent_tools import search_tools, DetailLevel

# Just names
tools = search_tools("weather", DetailLevel.NAMES)
# [{"name": "get_weather"}, ...]

# Names + descriptions
tools = search_tools("weather", DetailLevel.DESCRIPTIONS)
# [{"name": "get_weather", "description": "..."}, ...]

# Full schemas
tools = search_tools("weather", DetailLevel.FULL)
# [{"name": "get_weather", "description": "...", "parameters": {...}}, ...]
```

## Examples

See the `examples/` directory for complete examples:
- `weather_agent.py` - Weather queries with multiple tools

Run an example:
```bash
export MISTRAL_API_KEY=your_key_here
uv run python examples/weather_agent.py
```

## Development

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest

# Run tests with coverage
uv run pytest --cov=src --cov-report=term-missing

# Type checking
uv run mypy src/

# Linting
uv run ruff check src/

# Formatting
uv run ruff format src/
```

## Requirements

- Python 3.12+
- Mistral API key

## License

MIT

## Credits

Based on research from Anthropic on progressive tool disclosure for AI agents.
