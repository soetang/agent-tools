# Progressive Tool Disclosure for AI Agents - Requirements

**Date**: 2025-01-06  
**Status**: Draft

## 1. Overview

### Problem Statement

Current AI agent frameworks load all tool definitions into the model's context upfront, consuming massive token budgets before the agent even starts working. As agents scale to dozens or hundreds of tools, this approach becomes prohibitively expensive and slow. We need a system that discloses tools progressively, only loading definitions when they're actually needed.

### User Stories

**Primary:**
> As a **developer building AI agents**, I want to **define tools with simple Python decorators and have them discoverable on-demand**, so that **my agents can access hundreds of tools without consuming excessive tokens or slowing down responses**.

**Secondary:**

1. As a **developer**, I want to **switch between different LLM providers (starting with Mistral, later Claude/OpenAI)**, so that **I can choose the best model for my use case without rewriting tool definitions**.

2. As a **developer**, I want **tool discovery to use cached prompts**, so that **adding new tools during a conversation doesn't invalidate my prompt cache and increase costs**.

3. As a **developer**, I want **automatic JSON schema generation from Python type hints**, so that **I don't have to manually write and maintain tool schemas**.

### Success Criteria

- **Token reduction**: 85%+ reduction in upfront context consumption (based on Anthropic's research findings)
- **Faster responses**: Lower latency from smaller initial context
- **Better scaling**: Support 100+ tools without context explosion
- **Developer experience**: Simple Python decorators instead of manual schema writing
- **Cache preservation**: System prompt remains static across tool discovery

## 2. Functional Requirements

### Core Requirements

**Tool Definition & Registration:**

1. Developers can define tools using Python decorators (e.g., `@tool`)
2. System auto-generates JSON schemas from Python type hints, including support for:
   - Basic types: `str`, `int`, `float`, `bool`
   - Collections: `list`, `dict`
   - Optional parameters: `Optional[T]` or `T | None`
   - Pydantic models as return types and parameters
   - Dataclasses
3. Tools include descriptions and parameter documentation extracted from Google-style docstrings
4. Support for required vs optional parameters based on type hints and default values

**Tool Discovery (Progressive Disclosure):**

5. Implement a `search_tools` function that finds relevant tools by keyword/regex matching
6. `search_tools` accepts a `detail_level` parameter with three options:
   - `"names"`: Return only tool names
   - `"descriptions"`: Return tool names + descriptions
   - `"full"`: Return complete tool definitions with full JSON schemas
7. Initially load only the `search_tools` function in the system prompt
8. When agent searches for tools, return tool definitions in a message/tool response (not system prompt)
9. Developers can provide custom `search_tools` implementations (e.g., semantic search with embeddings)
10. System provides a sensible default `search_tools` implementation using regex/exact matching

**LLM Integration (Mistral):**

11. Integrate with Mistral API for agent execution
12. Handle tool calling in Mistral's native format
13. Support conversation loop: user message → agent response → tool calls → tool results → agent response
14. Tool calls are validated against generated schemas before execution

**Cache-Friendly Design:**

15. System prompt remains static (only contains `search_tools` definition)
16. New tool definitions disclosed via messages/tool responses to preserve prompt cache
17. Tool definitions never modify the original system prompt during a conversation

### Non-Functional Requirements

**Developer Experience:**
- Minimal boilerplate (just a decorator and docstring)
- Type hints are the source of truth for schemas
- Clear, readable error messages for common issues
- Full stack traces only for unexpected/unknown errors

**Code Quality:**
- Google-style docstrings required for all tools
- Schema generation happens at registration time (not per-request)
- Pydantic model support for complex data structures

### Constraints & Assumptions

**Constraints:**
- Python 3.14+ (leveraging latest type hint features)
- Start with Mistral API only (design for extensibility to Claude/OpenAI later)
- Simple regex/exact match for default tool search (no embeddings/vector search in prototype)
- Synchronous tools only (no async for v1)
- Single-threaded execution (no parallel tool calls initially)

**Assumptions:**
- Developers provide clear tool descriptions and parameter documentation in docstrings
- Tool execution is reasonably fast (no long-running operations)
- Tools are stateless or manage their own state

## 3. User Flows

### Happy Path: Developer defines and uses a tool

**Step 1: Developer defines a tool**
```python
@tool
def get_weather(city: str, units: str = "celsius") -> dict:
    """Get the current weather for a city.
    
    Args:
        city: The name of the city
        units: Temperature units (celsius or fahrenheit)
    
    Returns:
        Dictionary with temperature, conditions, and humidity
    """
    # implementation
```
→ System auto-generates JSON schema from type hints and docstring  
→ Tool is registered and searchable

**Step 2: Developer creates an agent with tools**
```python
agent = Agent(model="mistral-large", tools=[get_weather, get_time, calculate])
```
→ System loads only `search_tools` in the initial system prompt  
→ Other tools are available for discovery but not in context yet

**Step 3: User asks agent a question**
```python
response = agent.run("What's the weather in Paris?")
```
→ Agent receives message with only `search_tools` available  
→ Agent calls `search_tools(query="weather", detail_level="full")`  
→ System returns `get_weather` tool definition in a tool response  
→ Agent now sees `get_weather` and calls it with `city="Paris"`  
→ Agent returns final answer to user

### Error Scenarios

**1. Tool search finds no matches**
- User asks: "What's the stock price of AAPL?"
- Agent searches: `search_tools(query="stock", detail_level="full")`
- System returns: Empty list with message "No tools found matching 'stock'"
- Agent tells user: "I don't have access to stock price tools"

**2. Tool call with invalid parameters**
- Agent calls: `get_weather(city=123)` (wrong type - int instead of str)
- System validates against schema before execution
- Returns error: "Parameter 'city' must be string, got int"
- Agent retries with correct parameters: `get_weather(city="Paris")`

**3. Tool execution fails**
- Agent calls: `get_weather(city="InvalidCity")`
- Tool raises exception during execution (e.g., API error, invalid city)
- System catches exception and returns user-friendly error message to agent
- Agent handles gracefully: "I couldn't retrieve weather for that city. Please check the city name."

### Edge Cases

**1. Multiple tools match search query**
- Agent searches: `search_tools(query="time", detail_level="full")`
- Multiple tools match: `get_time`, `get_timezone`, `calculate_time_difference`
- System returns all matching tools with full schemas
- Agent chooses the most relevant one based on user's question

**2. Broad/empty search query (get overview of all tools)**
- Agent searches: `search_tools(query="", detail_level="descriptions")`
- System returns all registered tools with names + descriptions only
- Agent can review capabilities and search more specifically if needed

**3. No tools registered**
- Developer creates agent with empty tool list: `Agent(model="mistral-large", tools=[])`
- Agent only has `search_tools` which returns empty results
- Agent communicates to user: "I don't have any tools available to help with that task."

**4. Custom search implementation**
- Developer provides custom semantic search: `agent = Agent(model="mistral-large", tools=[...], search_fn=semantic_search)`
- Agent uses custom search instead of default regex matching
- System integrates seamlessly with custom search logic

## 4. Test Scenarios

### Happy Path Testing

**Test 1: Tool discovery and execution**
- Developer defines a tool with `@tool` decorator
- Agent receives user question requiring that tool
- Agent searches for tool with `search_tools`
- Agent receives definition and calls tool with correct parameters
- **Verify**: Tool is discovered, called with correct params, returns expected result

**Test 2: Schema auto-generation from type hints**
- Developer defines tool with various type hints: `str`, `int`, `Optional[str]`, `dict`, `list[int]`, Pydantic model
- System generates JSON schema at registration time
- **Verify**: Schema correctly represents all parameter types, required vs optional, and complex types

**Test 3: Cache preservation during tool disclosure**
- Agent starts conversation with initial system prompt (only `search_tools`)
- Agent discovers new tool during conversation via `search_tools`
- Tool definition returned in message/tool response
- **Verify**: System prompt remains unchanged, tool disclosed via message, cache preserved

**Test 4: Different detail levels in search**
- Agent calls `search_tools(query="weather", detail_level="names")`
- Agent calls `search_tools(query="weather", detail_level="descriptions")`
- Agent calls `search_tools(query="weather", detail_level="full")`
- **Verify**: Each call returns appropriate level of detail (names only, names+descriptions, full schemas)

### Error Condition Testing

**Test 5: Invalid parameter types**
- Agent calls tool with wrong parameter type
- System validates against schema and rejects call
- **Verify**: Clear error message indicating expected vs actual type

**Test 6: Tool execution exception**
- Tool raises exception during execution
- System catches and formats error
- **Verify**: Agent receives user-friendly error message (not raw stack trace for known errors)

**Test 7: No matching tools found**
- Agent searches for non-existent tool
- **Verify**: Returns empty list with helpful message

### Edge Case Testing

**Test 8: Multiple matching tools**
- Multiple tools match search query
- **Verify**: All matching tools returned, agent can choose appropriate one

**Test 9: Empty/broad search query**
- Agent searches with empty string or very broad term
- **Verify**: Returns all tools with names + descriptions at appropriate detail level

**Test 10: Custom search implementation**
- Developer provides custom `search_tools` function
- **Verify**: Agent uses custom search, integration works seamlessly

## 5. Out of Scope

The following features are explicitly **NOT** included in this prototype:

### Advanced Search Methods
- ❌ Semantic search with embeddings
- ❌ Vector databases for tool storage
- ❌ Fuzzy matching algorithms
- ✅ Simple regex/exact keyword matching only (default implementation)

### Code Execution / Programmatic Tool Calling
- ❌ Tools called from code execution environment
- ❌ Programmatic tool orchestration
- ✅ Direct tool calling only (standard function invocation)

### Tool Use Examples
- ❌ Providing usage examples in tool definitions
- ❌ Few-shot examples for tool calling
- ✅ Schema + docstring description only

### Multi-LLM Support
- ❌ Claude API integration
- ❌ OpenAI API integration
- ❌ Other LLM providers
- ✅ Mistral only for prototype (but design for extensibility)

### Advanced Features
- ❌ Async/parallel tool execution
- ❌ Tool versioning
- ❌ Tool permissions/access control
- ❌ Streaming responses
- ❌ Tool result caching
- ❌ Conversation state persistence
- ❌ Tool composition (chaining tools automatically)

### Production Readiness
- ❌ Comprehensive error handling for all edge cases
- ❌ Rate limiting
- ❌ Retry logic with exponential backoff
- ❌ Detailed logging/telemetry
- ❌ Performance optimization and benchmarking
- ❌ Security hardening (input sanitization, sandboxing)

### Deferred to Future Versions
- Tool already disclosed detection (avoid duplicate loading in context)
- Multi-turn conversation state management
- Tool execution timeouts
- Tool dependency resolution (tool A requires tool B)

## 6. Open Questions

**Resolved:**
- ✅ Search detail levels: Explicit `detail_level` parameter with "names", "descriptions", "full"
- ✅ Tool return types: Full Pydantic model support
- ✅ Docstring format: Google style (ensure agents.md documents this)
- ✅ Error reporting: User-friendly by default, stack traces only for unexpected errors
- ✅ Custom search: Developers can override `search_tools` with custom implementations

**Still Open:**
- None at this time

## 7. References

### Inspiration & Research
- [Anthropic: Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp)
  - Progressive disclosure concept
  - Token savings from on-demand tool loading
  - 85%+ context reduction findings
- [Anthropic: Advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use)
  - Tool Search Tool pattern
  - Detail level parameters
  - Cache-friendly tool disclosure via messages

### Technical Stack
- Python 3.14+
- Mistral API (initial LLM provider)
- Pydantic (data validation and schema generation)
- Type hints (schema source of truth)

### Related Documentation
- `agents.md` - Should document Google-style docstring requirement
