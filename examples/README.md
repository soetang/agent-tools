# Examples

## `simple_demo.py` - Progressive Disclosure Demo

Shows how progressive disclosure works by printing the message history in a readable markdown format.

**Run it:**
```bash
export MISTRAL_API_KEY=your_key_here
uv run python examples/simple_demo.py

# Or view example output without API key
cat examples/simple_demo_output.md
```

**What you'll see:**
- The complete conversation between user, system, assistant, and tools
- How the agent calls `search_tools` to discover available tools
- How tool schemas are returned in the conversation
- How the agent then calls the actual tool with the discovered schema
- The final response to the user

This clearly demonstrates that the agent learns tools through conversation history, not through an expanding tools array sent to the LLM.
