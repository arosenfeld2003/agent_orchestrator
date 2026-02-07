"""Assignment 3: Agent Memory demo."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent_orchestrator.agent import Agent
from agent_orchestrator.tools.keyword_scanner import KeywordScannerTool
from agent_orchestrator.tools.word_count import WordCountTool

agent = Agent("AnalyzerAgent", tools=[KeywordScannerTool(), WordCountTool()])

print("=== Assignment 3: Agent Memory ===\n")

inputs = [
    "System running normally",
    "Error detected in module X",
    "Another error in module Y",
    "Error again in module Z",
    "All systems recovered",
]

for text in inputs:
    result = agent.run(text)
    print(f"Input: {result['input']}")
    print(f"  Classification: {result['classification']}")
    print(f"  Action: {result['action']}")
    print(f"  Memory size: {agent._memory.size}")
    print()
