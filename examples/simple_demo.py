"""
Simple demo - just shows the message history

Run with: export MISTRAL_API_KEY=your_key && uv run python examples/simple_demo.py
"""

import json
import os
from agent_tools import Agent, tool


@tool
def get_weather(city: str) -> dict:
    """Get current weather for a city."""
    return {"city": city, "temp": 20, "conditions": "sunny"}


@tool
def calculate(expression: str) -> float:
    """Calculate a math expression."""
    return eval(expression, {"__builtins__": {}}, {})


def main():
    if not os.getenv("MISTRAL_API_KEY"):
        print("Set MISTRAL_API_KEY environment variable")
        return
    
    # Create agent
    agent = Agent(tools=[get_weather, calculate])
    
    # Run query
    print("Running: What's the weather in Paris?\n")
    response = agent.run("What's the weather in Paris?")
    
    # Print message history
    print("\n" + "=" * 80)
    print("MESSAGE HISTORY (what was sent to LLM)")
    print("=" * 80)
    print(json.dumps(agent.messages, indent=2, default=str))
    
    print("\n" + "=" * 80)
    print(f"FINAL RESPONSE: {response}")
    print("=" * 80)


if __name__ == "__main__":
    main()
