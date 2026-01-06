"""
Simple demo - shows message history in markdown format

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
    print(f"**Query:** {query}\n")
    response = agent.run(query)
    
    # Print message history in markdown
    print("\n---\n")
    print("## Message History\n")
    
    for idx, msg in enumerate(agent.messages, 1):
        role = msg['role']
        
        print(f"### Message {idx}: {role}\n")
        
        # Content
        if msg.get('content'):
            print(f"{msg['content']}\n")
        
        # Tool calls
        if msg.get('tool_calls'):
            print("**Tool Calls:**")
            for tc in msg['tool_calls']:
                name = tc['function']['name']
                args = tc['function']['arguments']
                print(f"- {name}(`{args}`)")
            print()
        
        # Tool name for tool results
        if role == 'tool':
            print(f"**Tool:** {msg['name']}\n")
    
    print("---\n")
    print(f"**Final Answer:** {response}\n")


if __name__ == "__main__":
    main()
