"""Assignment 4: Orchestration & Observability demo."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent_orchestrator.agent import Agent
from agent_orchestrator.models import Message
from agent_orchestrator.orchestrator import Orchestrator
from agent_orchestrator.tools.keyword_scanner import KeywordScannerTool
from agent_orchestrator.tools.word_count import WordCountTool

# Set up agents and orchestrator
analyzer = Agent("AnalyzerAgent", tools=[KeywordScannerTool(), WordCountTool()])
reviewer = Agent("ReviewerAgent", tools=[KeywordScannerTool()])
orch = Orchestrator()
orch.register(analyzer)
orch.register(reviewer)

print("=== Assignment 4: Orchestration & Observability ===\n")

# Discover registered agents
print("Registered agents:")
for name, info in orch.discover().items():
    print(f"  {name}: capabilities={info['capabilities']}")
print()

# Send messages that build up to critical escalation
messages = [
    "System running normally",
    "Error detected in module X",
    "Another error in module Y",
    "Error again in module Z",  # should escalate to critical and forward
]

for text in messages:
    msg = Message(sender="orchestrator", recipient="AnalyzerAgent", content=text)
    response = orch.route(msg)
    print(f"Input: {text}")
    print(f"  Response from: {response.sender} → {response.recipient}")
    print(f"  Classification: {response.metadata.get('classification')}")
    print()

# Print full execution trace
print("--- Execution Trace ---")
orch.print_trace()
