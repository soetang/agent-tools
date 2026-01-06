---
date: 2026-01-06T11:11:29+01:00
researcher: Claude
git_commit: c02c838b72ec2819c0d7512122acd89e2eea76fd
branch: master
repository: agent-tools
topic: "Comprehensive Codebase Analysis for README Documentation"
tags: [research, codebase, progressive-disclosure, agent-tools, api-documentation]
status: complete
last_updated: 2026-01-06
last_updated_by: Claude
---

# Research: Agent-Tools Codebase for README Documentation

**Date**: 2026-01-06T11:11:29+01:00
**Researcher**: Claude
**Git Commit**: c02c838b72ec2819c0d7512122acd89e2eea76fd
**Branch**: master
**Repository**: agent-tools

## Research Question

Conduct comprehensive research of the agent-tools codebase to understand its architecture, components, patterns, and public API for the purpose of writing an effective README.

## Summary

The agent-tools library is a Python package that implements **progressive tool disclosure** for AI agents, reducing token consumption by 85%+ while enabling scalability to 100+ tools. Instead of loading all tool definitions upfront in the LLM's context window, agents start with only a `search_tools` function and discover other tools on-demand during conversation.

The system consists of 7 core components:
1. **Tool Registration** (@tool decorator, schema generation)
2. **Tool Registry** (global singleton storage)
3. **Tool Search** (keyword/regex-based discovery with three detail levels)
4. **Agent Orchestration** (multi-turn conversation management)
5. **Tool Execution** (validation and safe execution)
6. **Parameter Validation** (JSON schema-based type checking)
7. **Mistral Integration** (API wrapper for tool-aware chat)

## Detailed Findings

### 1. Core Architecture

The library uses a **multi-layer architecture** for progressive tool disclosure:

**Layer 1: Registration & Schema Generation**
- `@tool` decorator (`src/agent_tools/tool.py:29-61`) extracts metadata from decorated functions
- `generate_schema()` (`src/agent_tools/schema.py:9-65`) converts Python type hints to JSON schemas
- `ToolRegistry` (`src/agent_tools/registry.py:6-55`) stores tools in global singleton
- Automatic type mapping: str→string, int→integer, list[T]→array, Optional[T]→nullable

**Layer 2: Tool Discovery**
- `search_tools()` (`src/agent_tools/search.py:70-98`) searches global registry with regex patterns
- `_search_in_tools()` (`src/agent_tools/search.py:20-67`) implements core search logic
- Three detail levels: NAMES (names only), DESCRIPTIONS (names + descriptions), FULL (complete schemas)
- Case-insensitive regex matching on tool names and descriptions

**Layer 3: Agent Orchestration**
- `Agent` class (`src/agent_tools/agent.py:17-190`) manages conversation loops
- **Key pattern**: Always provides ONLY `search_tools` to LLM at line 91, never expands tool list
- Tools disclosed through conversation history as tool result messages, not through expanded tool definitions
- Tracks disclosed tools in `disclosed_tools` set (lines 55, 186-189) but currently unused

**Layer 4: Execution & Validation**
- `ToolExecutor` (`src/agent_tools/executor.py:10-83`) orchestrates tool execution
- `validate_tool_arguments()` (`src/agent_tools/validation.py:6-53`) performs three-stage validation:
  1. Required parameter check
  2. Unknown parameter detection
  3. Type validation against JSON schema
- Custom `ToolExecutionError` exception for user-friendly error messages

**Layer 5: API Integration**
- `MistralClient` (`src/agent_tools/mistral_client.py:9-54`) wraps Mistral SDK
- API key from constructor parameter or `MISTRAL_API_KEY` environment variable
- Tool-aware chat completion with message history

### 2. Progressive Disclosure Mechanism

**How It Works** (`src/agent_tools/agent.py:91`):
- Agent.run() always calls Mistral API with **only** `search_tools` definition
- Agent must call `search_tools` to discover available tools
- Search executes within agent's scoped tools (not global registry) via executor
- Results include tool schemas at detail_level="full"
- Results added to conversation as tool result messages
- Agent learns tools from conversation history, not from expanded API tool definitions

**Token Savings**:
- Traditional: N tools × ~500 tokens = 5,000 tokens for 10 tools
- Progressive: search_tools definition only = ~200 tokens
- **Savings: ~85% for 10+ tools** (from README.md:66-68)

**Search Flow** (`src/agent_tools/executor.py:35-46`):
1. Executor detects `tool_name == "search_tools"` special case
2. Calls `_search_in_tools()` with executor's tools (not global registry)
3. Regex pattern matches tool names and descriptions (case-insensitive)
4. Returns formatted results based on detail level
5. Agent receives schemas as tool result message
6. Subsequent calls still use only search_tools in API (no expansion)

### 3. Tool System Components

**@tool Decorator** (`src/agent_tools/tool.py:29-61`):
- Requires complete type hints for all parameters (raises ValueError at schema.py:46-48)
- Requires docstring (raises ValueError at schema.py:30-31)
- Calls `generate_schema(func)` to extract metadata
- Registers in global registry via `register_tool(metadata)`
- Returns original function unchanged (transparent decorator)

**Schema Generation** (`src/agent_tools/schema.py:9-65`):
- Uses `inspect.signature()` and `get_type_hints()` for extraction
- Creates JSON Schema with properties, required arrays
- Type conversion via `_type_to_json_schema()` at lines 68-117:
  - Basic types: str, int, float, bool
  - Generics: list[T] → array with items, dict → object
  - Optional[T] → adds "nullable": True
  - Pydantic models via `model_json_schema()`
- Required parameters: checks `param.default == inspect.Parameter.empty`

**Tool Registry** (`src/agent_tools/registry.py:6-55`):
- Global singleton instance at line 45
- Dictionary storage: `_tools: dict[str, ToolMetadata]`
- Methods: register(), get(), list_all(), clear()
- Used by `search_tools()` for global search
- Agent uses scoped tools in executor, not global registry

**Search System** (`src/agent_tools/search.py`):
- `search_tools()` searches global registry (lines 70-98)
- `_search_in_tools()` core logic works on any tool list (lines 20-67)
- `DetailLevel` enum: NAMES, DESCRIPTIONS, FULL (lines 12-17)
- `create_search_tool_definition()` generates Mistral tool schema (lines 104-151)
- Default detail_level: "descriptions" (search.py:145)

### 4. Agent Class Implementation

**Initialization** (`src/agent_tools/agent.py:24-55`):
- Constructor accepts: tools, model, api_key, search_fn, system_prompt
- Creates MistralClient with model and api_key (line 41)
- Converts tools list to dict mapping name → ToolMetadata (line 42)
- Creates ToolExecutor with tools dict (line 43)
- Sets search function (defaults to search_tools at line 44)
- Builds default system prompt emphasizing search_tools (lines 57-71)
- Initializes message history with system prompt (lines 50-52)
- Creates empty disclosed_tools set (line 55)

**run() Method Flow** (`src/agent_tools/agent.py:73-174`):
1. **Line 84**: Appends user message to conversation history
2. **Lines 87-168**: Conversation loop (max_turns iterations, default 10)
3. **Lines 89-92**: Calls Mistral API with messages + only search_tools definition
4. **Lines 95-96**: Extracts message from first choice
5. **Lines 99-107**: Adds assistant message to history (content + tool_calls)
6. **Lines 110-168**: If tool calls present:
   - Extract tool name and arguments (lines 113-118)
   - Execute via executor.execute_tool_call() (line 122)
   - Format result via format_tool_result() (line 125)
   - Handle search results tracking (lines 128-129)
   - Add tool result message to history (lines 132-139)
   - Error handling with ToolExecutionError (lines 141-150)
   - Generic exception handling (lines 152-165)
7. **Line 171**: Returns final content if no tool calls
8. **Line 174**: Returns timeout message if max turns reached

**System Prompt** (`src/agent_tools/agent.py:63-71`):
- Instructs agent to use search_tools for discovery
- Emphasizes searching with keywords before using tools
- Examples: "weather", "time", "calculate"

### 5. Tool Execution & Validation

**ToolExecutor Class** (`src/agent_tools/executor.py:10-83`):
- Stores tools dict in `self.tools` (line 19)
- `execute_tool_call()` five-stage pipeline:
  1. **Lines 34-46**: Special search_tools handling (searches executor's tools)
  2. **Lines 48-58**: Tool lookup (raises error if not found)
  3. **Lines 60-70**: Argument validation via validate_tool_arguments()
  4. **Lines 72-76**: Function execution with `tool_metadata.function(**arguments)`
  5. **Lines 76-82**: Exception handling (wraps in ToolExecutionError)

**Validation System** (`src/agent_tools/validation.py:6-109`):
- `validate_tool_arguments()` returns tuple `(bool, str | None)`
- Three validation stages:
  1. **Lines 24-31**: Required parameter check (compares against schema.required)
  2. **Lines 34-41**: Unknown parameter detection (validates against schema.properties)
  3. **Lines 44-48**: Type validation via `_validate_type()` helper
- Type checking supports: string, integer, number, boolean, array, object
- Integer validation excludes bool (line 79): `isinstance(value, int) and not isinstance(value, bool)`
- Number accepts both int and float (line 85)

**Result Formatting** (`src/agent_tools/executor.py:85-101`):
- Dict/list → `json.dumps(result, indent=2)` (lines 96-97)
- String → unchanged (lines 98-99)
- Other → `str(result)` (lines 100-101)

**Error Handling**:
- Custom `ToolExecutionError` exception (validation.py:112-128)
- Stores tool_name, message, original_error attributes
- Agent catches and adds to conversation (agent.py:141-150, 152-165)
- Allows agent to recover from errors and continue

### 6. Mistral API Integration

**MistralClient Class** (`src/agent_tools/mistral_client.py:9-54`):
- Wrapper around Mistral SDK's `Mistral` class
- Constructor accepts model (default: "mistral-large-latest") and api_key
- API key resolution: parameter → environment variable → error (lines 22-28)
- Environment variable: `MISTRAL_API_KEY` (line 23)

**chat() Method** (`src/agent_tools/mistral_client.py:33-54`):
- Signature: `chat(messages, tools=None) -> Any`
- Calls `self.client.chat.complete()` with model, messages, tools (lines 48-52)
- Returns raw Mistral API response
- Type ignore comments for SDK compatibility (lines 50-51)

**Message Format** (used throughout agent.py):
- System: `{"role": "system", "content": prompt}` (line 50-52)
- User: `{"role": "user", "content": message}` (line 84)
- Assistant: `{"role": "assistant", "content": ..., "tool_calls": ...}` (lines 99-107)
- Tool: `{"role": "tool", "name": ..., "content": ..., "tool_call_id": ...}` (lines 132-139)

### 7. Public API Surface

**Exported Symbols** (`src/agent_tools/__init__.py:9-19`):
1. `tool` - Decorator for tool registration
2. `ToolMetadata` - Data class for tool metadata
3. `search_tools` - Function to search for tools
4. `DetailLevel` - Enum for search detail levels
5. `SearchFunction` - Type alias for custom search functions
6. `MistralClient` - Mistral API client wrapper
7. `ToolExecutor` - Tool execution handler
8. `format_tool_result` - Result formatting utility
9. `Agent` - Main agent class

**Primary User Entry Points**:
- `@tool` decorator for tool registration
- `Agent(tools, model, api_key, search_fn, system_prompt)` for agent creation
- `agent.run(user_message, max_turns)` for conversation execution
- `search_tools(query, detail_level)` for manual tool discovery
- `generate_schema(func)` for manual schema generation (not in __all__ but used in examples)

**Configuration Options**:
- Agent.tools: List of ToolMetadata objects
- Agent.model: Mistral model identifier
- Agent.api_key: API key or use MISTRAL_API_KEY env var
- Agent.search_fn: Custom search implementation
- Agent.system_prompt: Custom agent instructions
- Agent.run(max_turns): Conversation iteration limit

### 8. Examples & Test Coverage

**Examples** (`examples/` directory):
- `weather_agent.py` (90 lines): Demonstrates progressive disclosure with 3 weather-related tools
  - Shows @tool decorator usage (implied by imports)
  - Uses generate_schema() for manual schema generation (lines 63-67)
  - Creates Agent with tools list (line 70)
  - Demonstrates natural language queries (lines 72-85)

**Test Files** (9 files, 1,787 total lines):

**Unit Tests** (6 files):
- `test_tool.py` (48 lines): Decorator registration, function preservation
- `test_schema.py` (81 lines): Type mapping, required/optional detection, error cases
- `test_registry.py` (86 lines): CRUD operations, lifecycle management
- `test_validation.py` (212 lines): Parameter validation, type checking, error handling
- `test_search.py` (215 lines): Query filtering, detail levels, regex patterns
- `test_executor.py` (224 lines): Tool execution, validation, error wrapping, result formatting

**Integration Tests** (3 files):
- `test_agent.py` (185 lines): Agent initialization, message history, disclosed tools tracking
- `test_comprehensive_phase1.py` (209 lines): Registration + schema generation end-to-end
- `test_comprehensive_phase2.py` (259 lines): Discovery system end-to-end
- `test_comprehensive_phase4.py` (263 lines): Agent orchestration end-to-end with live API tests

**Test Infrastructure**:
- `conftest.py` (14 lines): Auto-fixture to clear registry before/after each test
- Live API tests conditional on `MISTRAL_API_KEY` environment variable
- Comprehensive coverage of happy paths and error conditions

**Coverage Areas**:
- Type system: str, int, float, bool, list[T], dict, Optional[T]
- Validation: required params, unknown params, type mismatches
- Error handling: tool not found, validation failures, execution errors
- Search: regex patterns, case-insensitive, three detail levels
- Progressive disclosure: tracking, conversation history management

### 9. Key Design Patterns

**Factory Pattern via Decorator**:
- @tool decorator acts as factory (`src/agent_tools/tool.py:29`)
- Automatically creates ToolMetadata from function definitions
- Delegates to generate_schema() for extraction
- Registers in global singleton

**Repository Pattern**:
- ToolRegistry encapsulates storage (`src/agent_tools/registry.py:6`)
- Interface: register(), get(), list_all(), clear()
- Internal _tools dict hidden from consumers
- Global singleton via get_registry()

**Strategy Pattern**:
- Agent.search_fn parameter allows custom implementations
- Defaults to search_tools function
- Used in create_search_tool_definition()

**Progressive Disclosure Pattern** (core innovation):
- Agent always receives only search_tools in API calls
- Tool discovery happens through conversation history
- disclosed_tools set tracks discoveries (currently unused for API calls)
- Enables scaling to 100+ tools without context explosion

**Two-Tier Search Architecture**:
- _search_in_tools() - core logic on any tool list
- search_tools() - searches global registry
- ToolExecutor uses _search_in_tools() for agent-scoped search
- Same logic for global and scoped contexts

## Code References

### Core Components
- `src/agent_tools/tool.py:29-61` - @tool decorator implementation
- `src/agent_tools/schema.py:9-65` - Schema generation from type hints
- `src/agent_tools/registry.py:6-55` - Global tool registry
- `src/agent_tools/search.py:70-98` - Tool search function
- `src/agent_tools/agent.py:73-174` - Agent.run() conversation loop
- `src/agent_tools/executor.py:21-82` - Tool execution pipeline
- `src/agent_tools/validation.py:6-109` - Parameter validation system
- `src/agent_tools/mistral_client.py:33-54` - Mistral API integration

### Key Implementation Details
- `src/agent_tools/agent.py:91` - Progressive disclosure (only search_tools provided)
- `src/agent_tools/schema.py:68-117` - Type to JSON schema conversion
- `src/agent_tools/search.py:20-67` - Core search logic with regex
- `src/agent_tools/executor.py:35-46` - Special search_tools handling
- `src/agent_tools/validation.py:56-109` - Type checking implementation
- `src/agent_tools/agent.py:186-189` - disclosed_tools tracking

### Public API
- `src/agent_tools/__init__.py:9-19` - Exported symbols
- `src/agent_tools/agent.py:24-55` - Agent constructor
- `src/agent_tools/search.py:104-151` - search_tools tool definition
- `src/agent_tools/tool.py:11-26` - ToolMetadata data class

### Examples & Tests
- `examples/weather_agent.py` - Complete usage example
- `tests/test_comprehensive_phase*.py` - End-to-end integration tests
- `tests/conftest.py:8-13` - Test isolation fixture

## Architecture Documentation

### Progressive Disclosure Pattern

The library implements progressive disclosure through a **conversation-based learning pattern** rather than dynamic API tool expansion:

1. **Initial State**: Agent starts with only search_tools in Mistral API call
2. **Discovery Request**: Agent calls search_tools with query (e.g., "weather")
3. **Search Execution**: Executor intercepts, searches agent's scoped tools
4. **Result Delivery**: Full schemas returned as tool result message in conversation
5. **Learning**: Agent reads schemas from conversation history
6. **Tool Usage**: Agent can now call discovered tools
7. **Persistence**: Every subsequent API call still includes only search_tools (no expansion)

This differs from traditional approaches where discovered tools would be added to the tools parameter in subsequent API calls.

### Data Flow

**Registration Flow**:
```
@tool decorator
  → generate_schema(func)
    → inspect.signature() + get_type_hints()
    → _type_to_json_schema() for each param
    → ToolMetadata creation
  → register_tool(metadata)
    → _global_registry.register()
      → _tools[name] = metadata
```

**Agent Execution Flow**:
```
Agent.run(message)
  → Add user message to history
  → Loop (max_turns):
    → client.chat(messages, tools=[search_tools])
    → If tool_calls:
      → executor.execute_tool_call(name, args)
        → If "search_tools": _search_in_tools(executor.tools)
        → Else: validate → execute → return
      → format_tool_result(result)
      → Add tool result to history
    → Else: return final response
```

**Search Flow**:
```
search_tools(query, detail_level)
  → get_registry().list_all()
  → _search_in_tools(tools, query, detail_level)
    → re.compile(query, re.IGNORECASE)
    → Filter tools by regex match on name/description
    → Format by detail_level:
      - NAMES: [{"name": ...}]
      - DESCRIPTIONS: [{"name": ..., "description": ...}]
      - FULL: [{"name": ..., "description": ..., "parameters": ...}]
```

**Validation Flow**:
```
validate_tool_arguments(name, schema, args)
  → Check required params (schema.required vs args.keys())
  → Check unknown params (args.keys() vs schema.properties.keys())
  → For each arg:
    → _validate_type(value, schema.properties[key])
      → isinstance() checks for each JSON schema type
  → Return (True, None) or (False, error_message)
```

### Technology Stack

**Runtime Dependencies** (`pyproject.toml:10-12`):
- Python 3.12+
- mistralai >= 1.10.0 (Mistral API client)
- pydantic >= 2.12.5 (for Pydantic model schema support)

**Development Dependencies** (`pyproject.toml:23-28`):
- mypy >= 1.19.1 (type checking)
- pytest >= 9.0.2 (testing framework)
- pytest-cov >= 7.0.0 (coverage reporting)
- ruff >= 0.14.10 (linting and formatting)

**Build System** (`pyproject.toml:18-20`):
- hatchling (build backend)

### Project Structure

```
agent-tools/
├── src/agent_tools/         # Source code
│   ├── __init__.py          # Public API exports
│   ├── agent.py             # Agent orchestration
│   ├── executor.py          # Tool execution
│   ├── mistral_client.py    # API wrapper
│   ├── registry.py          # Tool storage
│   ├── schema.py            # Schema generation
│   ├── search.py            # Tool discovery
│   ├── tool.py              # @tool decorator
│   └── validation.py        # Parameter validation
├── examples/                # Usage examples
│   └── weather_agent.py     # Weather agent demo
├── tests/                   # Test suite
│   ├── conftest.py          # Test fixtures
│   ├── test_*.py            # Unit tests (6 files)
│   └── test_comprehensive_*.py  # Integration tests (3 files)
├── pyproject.toml           # Project configuration
├── README.md                # Documentation
└── agents.md                # Development instructions
```

## Open Questions

1. **disclosed_tools Usage**: The `disclosed_tools` set is tracked but never used to modify subsequent API calls. Is this infrastructure for future features where disclosed tools might be added to the tools parameter?

2. **Global vs Scoped Registry**: Why does the executor search its scoped tools while `search_tools()` searches the global registry? This creates two separate tool namespaces.

3. **Error Recovery**: How do agents typically recover from tool execution errors? Tests show errors are added to conversation, but recovery patterns aren't documented.

4. **Custom Search Functions**: The Agent accepts custom `search_fn` but there are no examples or tests demonstrating this capability.

5. **Pydantic Support**: Schema generation supports Pydantic models via `model_json_schema()`, but there are no examples or tests of this feature.

6. **Tool Return Types**: ToolMetadata includes `return_type` field but it's not used in validation or execution. What's its intended purpose?

## Related Research

This is the first research document for the agent-tools repository.

## Recommendations for README

Based on this research, an effective README should:

1. **Lead with the Problem**: Context window limitations with traditional tool loading
2. **Show the Solution**: Progressive disclosure pattern reduces tokens by 85%
3. **Quick Start**: Simple example with @tool decorator and Agent.run()
4. **Explain How It Works**: 
   - Agent starts with only search_tools
   - Discovers tools through conversation
   - Tools learned from conversation history, not expanded tool definitions
5. **Show Type Safety**: Automatic schema generation from type hints
6. **Document Public API**: 
   - @tool decorator requirements (docstring + type hints)
   - Agent constructor parameters
   - search_tools() function and DetailLevel options
7. **Provide Examples**: Weather agent showing multi-tool coordination
8. **Include Development**: Testing, linting, type checking commands
9. **Configuration**: Environment variables (MISTRAL_API_KEY), model selection
10. **Architecture**: Brief explanation of progressive disclosure mechanism

The current README (160 lines) already covers most of these areas well. Key strengths:
- Clear problem statement (lines 65-72)
- Progressive disclosure explanation (lines 54-62)
- Quick start with decorator (lines 28-52)
- Examples section (lines 116-124)
- Development instructions (lines 126-146)

Potential improvements based on codebase analysis:
- Add diagram showing conversation flow with search_tools
- Document the three DetailLevel options more prominently
- Show example of custom search_fn usage
- Explain error handling and ToolExecutionError
- Document Pydantic model support
- Add badge for test coverage
- Include more complex multi-turn conversation example
