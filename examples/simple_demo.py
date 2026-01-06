"""
Simple demo - shows message history in readable format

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
    query = "What's the weather in Paris?"
    print(f"Query: {query}\n")
    response = agent.run(query)
    
    # Print message history
    print("\n" + "=" * 80)
    print("MESSAGE HISTORY")
    print("=" * 80 + "\n")
    
    for idx, msg in enumerate(agent.messages, 1):
        role = msg['role'].upper()
        print(f"[{idx}] {role}:")
        
        # Show content if present
        if msg.get('content'):
            print(f"    {msg['content']}")
        
        # Show tool calls if present
        if msg.get('tool_calls'):
            print("    Tool calls:")
            for tc in msg['tool_calls']:
                name = tc['function']['name']
                args = tc['function']['arguments']
                print(f"      - {name}({args})")
        
        # Show tool name if it's a tool result
        if role == 'TOOL':
            print(f"    Tool: {msg['name']}")
        
        print()
    
    print("=" * 80)
    print(f"FINAL ANSWER: {response}")
    print("=" * 80)


if __name__ == "__main__":
    main()
