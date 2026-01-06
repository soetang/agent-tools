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
    
    # Print message history in simple format
    print("\n" + "=" * 80)
    print("CONVERSATION HISTORY")
    print("=" * 80 + "\n")
    
    for idx, msg in enumerate(agent.messages, 1):
        role = msg['role'].upper()
        
        if role == 'SYSTEM':
            print(f"[{idx}] {role}: <system prompt>")
        
        elif role == 'USER':
            print(f"[{idx}] {role}: {msg['content']}")
        
        elif role == 'ASSISTANT':
            if msg.get('tool_calls'):
                for tc in msg['tool_calls']:
                    name = tc['function']['name']
                    args = tc['function']['arguments']
                    print(f"[{idx}] {role}: calls {name}({args})")
            else:
                print(f"[{idx}] {role}: {msg['content']}")
        
        elif role == 'TOOL':
            tool_name = msg['name']
            result = msg['content'][:100]
            print(f"[{idx}] {role} ({tool_name}): {result}...")
        
        print()
    
    print("=" * 80)
    print(f"FINAL ANSWER: {response}")
    print("=" * 80)


if __name__ == "__main__":
    main()
