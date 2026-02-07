import pytest
from agent_orchestrator.agent import Agent
from agent_orchestrator.memory import Memory
from agent_orchestrator.orchestrator import Orchestrator
from agent_orchestrator.tools.keyword_scanner import KeywordScannerTool
from agent_orchestrator.tools.word_count import WordCountTool


@pytest.fixture
def agent():
    return Agent("TestAgent")


@pytest.fixture
def keyword_scanner():
    return KeywordScannerTool()


@pytest.fixture
def word_count():
    return WordCountTool()


@pytest.fixture
def agent_with_tools():
    return Agent("ToolAgent", tools=[KeywordScannerTool(), WordCountTool()])


@pytest.fixture
def memory():
    return Memory()


@pytest.fixture
def agent_with_memory():
    return Agent("MemAgent", tools=[KeywordScannerTool(), WordCountTool()])


@pytest.fixture
def orchestrator():
    return Orchestrator()
