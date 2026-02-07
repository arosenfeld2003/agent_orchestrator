from agent_orchestrator.memory import Memory
from agent_orchestrator.agent import Agent
from agent_orchestrator.tools.keyword_scanner import KeywordScannerTool
from agent_orchestrator.tools.word_count import WordCountTool


# --- Assignment 3 Tests: Memory ---

class TestMemory:
    def test_store_and_recall(self, memory):
        memory.store({"input": "hello"})
        assert memory.recall() == [{"input": "hello"}]

    def test_capacity_eviction(self):
        mem = Memory(capacity=3)
        for i in range(5):
            mem.store({"val": i})
        assert mem.size == 3
        assert mem.recall()[0]["val"] == 2

    def test_recall_n(self, memory):
        for i in range(4):
            memory.store({"val": i})
        assert len(memory.recall(2)) == 2
        assert memory.recall(2)[0]["val"] == 2

    def test_search(self, memory):
        memory.store({"type": "issue", "data": "a"})
        memory.store({"type": "normal", "data": "b"})
        memory.store({"type": "issue", "data": "c"})
        results = memory.search("type", "issue")
        assert len(results) == 2

    def test_search_with_last_n(self, memory):
        memory.store({"type": "issue", "data": "a"})
        memory.store({"type": "normal", "data": "b"})
        memory.store({"type": "issue", "data": "c"})
        results = memory.search("type", "issue", last_n=2)
        assert len(results) == 1

    def test_size(self, memory):
        assert memory.size == 0
        memory.store({"x": 1})
        assert memory.size == 1

    def test_clear(self, memory):
        memory.store({"x": 1})
        memory.clear()
        assert memory.size == 0

    def test_configurable_capacity(self):
        mem = Memory(capacity=10)
        for i in range(12):
            mem.store({"val": i})
        assert mem.size == 10


class TestAgentEscalation:
    def test_two_errors_in_three_escalates(self, agent_with_memory):
        agent_with_memory.run("error one")
        agent_with_memory.run("error two")
        result = agent_with_memory.run("error three")
        assert result["classification"] == "critical"

    def test_errors_far_apart_no_escalation(self, agent_with_memory):
        agent_with_memory.run("error one")
        agent_with_memory.run("all good")
        agent_with_memory.run("still fine")
        result = agent_with_memory.run("error two")
        assert result["classification"] == "issue"

    def test_three_consecutive_errors_critical(self, agent_with_memory):
        agent_with_memory.run("error a")
        agent_with_memory.run("error b")
        result = agent_with_memory.run("error c")
        assert result["classification"] == "critical"

    def test_memory_independence_from_agent(self):
        mem = Memory()
        a1 = Agent("A1", memory=mem)
        a2 = Agent("A2")
        a1.run("error x")
        a2.run("error y")
        assert mem.size == 1
        assert a2._memory.size == 1
