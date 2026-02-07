# AI Agent Orchestrator

A multi-agent system built incrementally across 4 assignments, demonstrating core agent concepts — perception-decision-action loops, pluggable tools, memory with escalation, and multi-agent orchestration — all through clean OOP in pure Python, with no LLM dependencies.

## Prerequisites

- Python 3.10+
- pytest

## Setup

```bash
cd agent_orchestrator
pip install -r requirements.txt
```

## Running Tests

Run the full test suite (50 tests):

```bash
pytest -v
```

Run tests for a specific assignment:

```bash
pytest tests/test_agent.py -v        # Assignment 1 (agent loop)
pytest tests/test_tools.py -v        # Assignment 2 (tools)
pytest tests/test_memory.py -v       # Assignment 3 (memory)
pytest tests/test_orchestrator.py -v # Assignment 4 (orchestration)
```

## Project Structure

```
agent_orchestrator/
├── pyproject.toml
├── requirements.txt
├── agent_orchestrator/
│   ├── __init__.py
│   ├── agent.py                  # Agent class (evolves across all assignments)
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── base.py               # Tool ABC (Strategy pattern)
│   │   ├── keyword_scanner.py    # Scans for error keywords
│   │   └── word_count.py         # Counts words and characters
│   ├── memory.py                 # Bounded memory with recall and search
│   ├── models.py                 # Message and ExecutionTrace dataclasses
│   └── orchestrator.py           # Orchestrator (Mediator pattern)
├── tests/
│   ├── conftest.py               # Shared fixtures
│   ├── test_agent.py             # 14 tests
│   ├── test_tools.py             # 14 tests
│   ├── test_memory.py            # 12 tests
│   └── test_orchestrator.py      # 10 tests
└── examples/
    ├── run_assignment1.py
    ├── run_assignment2.py
    ├── run_assignment3.py
    └── run_assignment4.py
```

## Demo Scripts

Each assignment has a standalone demo script in the `examples/` directory. Run them from the project root.

---

### Assignment 1: Deterministic Agent Loop

Introduces the `Agent` class with a perceive-decide-act loop. The agent classifies input as `"issue"` (contains "error", case-insensitive) or `"normal"`, then returns a descriptive action string.

```bash
python examples/run_assignment1.py
```

**What to observe:**
- The agent processes each input through the full perceive → decide → act cycle
- Inputs containing "error" (any case) are classified as `"issue"`
- All other inputs are classified as `"normal"`

**Expected output:**

```
=== Assignment 1: Deterministic Agent Loop ===

Input: System running normally
  Classification: normal
  Action: Processed normal input: System running normally

Input: Error detected in module X
  Classification: issue
  Action: Flagged issue in input: Error detected in module X

Input: All checks passed
  Classification: normal
  Action: Processed normal input: All checks passed

Input: CRITICAL ERROR: disk full
  Classification: issue
  Action: Flagged issue in input: CRITICAL ERROR: disk full
```

---

### Assignment 2: Tools & Capabilities

Adds pluggable tools via the Strategy pattern. The agent now selects and delegates to tools based on classification rather than containing the processing logic itself.

- **KeywordScannerTool** — activates for `"issue"` inputs, scans for keywords like `error`, `fail`, `critical`, `warning`, `exception`
- **WordCountTool** — activates for `"normal"` inputs, counts words and characters

```bash
python examples/run_assignment2.py
```

**What to observe:**
- Normal inputs are handled by `WordCountTool` (word/character counts)
- Issue inputs are handled by `KeywordScannerTool` (lists found keywords)
- The agent delegates to tools — it no longer contains processing logic itself
- An agent without tools still works (backwards-compatible with Assignment 1)

**Expected output:**

```
=== Assignment 2: Tools & Capabilities ===

Input: System running normally
  Classification: normal
  Action: [WordCountTool] {'word_count': 3, 'char_count': 23}

Input: Error detected in module X
  Classification: issue
  Action: [KeywordScannerTool] {'found_keywords': ['error'], 'count': 1}

Input: All checks passed
  Classification: normal
  Action: [WordCountTool] {'word_count': 3, 'char_count': 17}

Input: CRITICAL ERROR: disk full
  Classification: issue
  Action: [KeywordScannerTool] {'found_keywords': ['error', 'critical'], 'count': 2}
```

---

### Assignment 3: Agent Memory

Adds a bounded `Memory` class (dependency-injected) that the agent uses to track history and escalate repeated issues. When 2 or more of the last 3 inputs were classified as `"issue"`, the current input is escalated to `"critical"`.

```bash
python examples/run_assignment3.py
```

**What to observe:**
- Memory size grows as inputs are processed (up to capacity of 5)
- The first two error inputs are classified as `"issue"`
- The third consecutive error triggers escalation to `"critical"` (2 of the last 3 were already `"issue"`)
- After a normal input, the escalation counter resets — future isolated errors stay as `"issue"`

**Expected output:**

```
=== Assignment 3: Agent Memory ===

Input: System running normally
  Classification: normal
  Action: [WordCountTool] {'word_count': 3, 'char_count': 23}
  Memory size: 1

Input: Error detected in module X
  Classification: issue
  Action: [KeywordScannerTool] {'found_keywords': ['error'], 'count': 1}
  Memory size: 2

Input: Another error in module Y
  Classification: issue
  Action: [KeywordScannerTool] {'found_keywords': ['error'], 'count': 1}
  Memory size: 3

Input: Error again in module Z
  Classification: critical
  Action: [KeywordScannerTool] {'found_keywords': ['error'], 'count': 1}
  Memory size: 4

Input: All systems recovered
  Classification: normal
  Action: [WordCountTool] {'word_count': 3, 'char_count': 21}
  Memory size: 5
```

---

### Assignment 4: Orchestration & Observability

Adds a multi-agent `Orchestrator` (Mediator pattern) that routes `Message` objects between agents, logs an `ExecutionTrace`, and supports automatic message chaining. When an agent classifies input as `"critical"`, its response is forwarded to `ReviewerAgent` for secondary processing.

```bash
python examples/run_assignment4.py
```

**What to observe:**

1. **Agent discovery** — the orchestrator lists all registered agents and their capabilities
2. **Normal routing** — the first three messages are handled by `AnalyzerAgent` and returned to the sender
3. **Escalation + chaining** — the fourth error ("Error again in module Z") is the third consecutive error, so `AnalyzerAgent` escalates to `"critical"` and the orchestrator automatically chain-routes the response to `ReviewerAgent`
4. **Execution trace** — the full trace at the end shows every routing, classification, and tool usage event in order

**Expected output:**

```
=== Assignment 4: Orchestration & Observability ===

Registered agents:
  AnalyzerAgent: capabilities=['KeywordScannerTool', 'WordCountTool']
  ReviewerAgent: capabilities=['KeywordScannerTool']

Input: System running normally
  Response from: AnalyzerAgent → orchestrator
  Classification: normal

Input: Error detected in module X
  Response from: AnalyzerAgent → orchestrator
  Classification: issue

Input: Another error in module Y
  Response from: AnalyzerAgent → orchestrator
  Classification: issue

Input: Error again in module Z
  Response from: ReviewerAgent → AnalyzerAgent
  Classification: issue

--- Execution Trace ---
[Orchestrator] Message from orchestrator to AnalyzerAgent
[Orchestrator] Classified as normal
[Orchestrator] AnalyzerAgent → WordCountTool
[Orchestrator] Message from orchestrator to AnalyzerAgent
[Orchestrator] Classified as issue
[Orchestrator] AnalyzerAgent → KeywordScannerTool
[Orchestrator] Message from orchestrator to AnalyzerAgent
[Orchestrator] Classified as issue
[Orchestrator] AnalyzerAgent → KeywordScannerTool
[Orchestrator] Message from orchestrator to AnalyzerAgent
[Orchestrator] Classified as critical
[Orchestrator] AnalyzerAgent → KeywordScannerTool
[Orchestrator] Message from AnalyzerAgent to ReviewerAgent
[Orchestrator] Classified as issue
[Orchestrator] ReviewerAgent → KeywordScannerTool
```

Note the last three trace lines: after `AnalyzerAgent` classifies the input as `critical`, the orchestrator chain-routes the message to `ReviewerAgent`, which processes it independently.

---

## Design Patterns

| Pattern | Where | Purpose |
|---------|-------|---------|
| **Strategy** | `Tool` ABC + `matches()` | Agent selects tools at runtime without hardcoding which one to use |
| **Dependency Injection** | `tools` and `memory` in Agent constructor | Components are testable, swappable, and independent |
| **Mediator** | `Orchestrator` | Agents communicate through a central hub; they don't know about each other |
| **Template Method** | `perceive → decide → act` loop | Fixed skeleton where each step evolves independently across assignments |

## Architecture

```
                    ┌─────────────┐
                    │ Orchestrator│
                    │  (Mediator) │
                    └──────┬──────┘
                           │ route / broadcast
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │  Agent A  │ │  Agent B  │ │  Agent C  │
        │           │ │           │ │           │
        │ perceive  │ │ perceive  │ │ perceive  │
        │ decide    │ │ decide    │ │ decide    │
        │ act       │ │ act       │ │ act       │
        └─────┬─────┘ └─────┬─────┘ └─────┬─────┘
              │              │              │
         ┌────┴────┐   ┌────┴────┐   ┌────┴────┐
         │  Tools  │   │  Tools  │   │  Tools  │
         │ Memory  │   │ Memory  │   │ Memory  │
         └─────────┘   └─────────┘   └─────────┘
```

Each agent is self-contained with its own tools and memory. The orchestrator only interacts through the public interface (`handle_message`, `capabilities`, `input_schema`). Adding a new agent is a single `orchestrator.register(agent)` call with zero changes to orchestrator code.
