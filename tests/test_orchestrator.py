import pytest

from agent_orchestrator.agent import Agent
from agent_orchestrator.models import Message
from agent_orchestrator.orchestrator import Orchestrator
from agent_orchestrator.tools.keyword_scanner import KeywordScannerTool
from agent_orchestrator.tools.word_count import WordCountTool


# --- Assignment 4 Tests ---

class TestOrchestrator:
    def test_register_and_route(self, orchestrator):
        agent = Agent("AnalyzerAgent", tools=[KeywordScannerTool()])
        orchestrator.register(agent)
        msg = Message(sender="user", recipient="AnalyzerAgent", content="error found")
        response = orchestrator.route(msg)
        assert response is not None
        assert response.sender == "AnalyzerAgent"

    def test_route_unknown_agent_raises(self, orchestrator):
        msg = Message(sender="user", recipient="GhostAgent", content="hello")
        with pytest.raises(ValueError, match="Unknown agent"):
            orchestrator.route(msg)

    def test_trace_logs_events(self, orchestrator):
        agent = Agent("A1", tools=[KeywordScannerTool()])
        orchestrator.register(agent)
        msg = Message(sender="user", recipient="A1", content="error happened")
        orchestrator.route(msg)
        trace = orchestrator.get_trace()
        event_types = [t.event_type for t in trace]
        assert "message_routed" in event_types
        assert "decision" in event_types
        assert "tool_usage" in event_types

    def test_trace_logs_tool_name(self, orchestrator):
        agent = Agent("A1", tools=[KeywordScannerTool()])
        orchestrator.register(agent)
        msg = Message(sender="user", recipient="A1", content="error happened")
        orchestrator.route(msg)
        tool_traces = [t for t in orchestrator.get_trace() if t.event_type == "tool_usage"]
        assert any("KeywordScannerTool" in t.detail for t in tool_traces)

    def test_discover(self, orchestrator):
        agent = Agent("A1", tools=[KeywordScannerTool(), WordCountTool()])
        orchestrator.register(agent)
        info = orchestrator.discover()
        assert "A1" in info
        assert "KeywordScannerTool" in info["A1"]["capabilities"]
        assert info["A1"]["input_schema"]["type"] == "text"

    def test_message_chaining_critical_forwarded(self, orchestrator):
        analyzer = Agent("AnalyzerAgent", tools=[KeywordScannerTool()])
        reviewer = Agent("ReviewerAgent", tools=[KeywordScannerTool()])
        orchestrator.register(analyzer)
        orchestrator.register(reviewer)

        # Build up error history for escalation
        orchestrator.route(Message(sender="user", recipient="AnalyzerAgent", content="error one"))
        orchestrator.route(Message(sender="user", recipient="AnalyzerAgent", content="error two"))
        # Third error should escalate to critical and chain to ReviewerAgent
        response = orchestrator.route(
            Message(sender="user", recipient="AnalyzerAgent", content="error three")
        )
        assert response.sender == "ReviewerAgent"

    def test_broadcast(self, orchestrator):
        a1 = Agent("A1", tools=[WordCountTool()])
        a2 = Agent("A2", tools=[WordCountTool()])
        orchestrator.register(a1)
        orchestrator.register(a2)
        results = orchestrator.broadcast("hello world")
        assert len(results) == 2

    def test_adding_new_agent_needs_no_orchestrator_changes(self, orchestrator):
        a1 = Agent("A1", tools=[KeywordScannerTool()])
        orchestrator.register(a1)
        # Add a completely new agent with no orchestrator code changes
        a2 = Agent("NewAgent", tools=[WordCountTool()])
        orchestrator.register(a2)
        msg = Message(sender="user", recipient="NewAgent", content="hello")
        response = orchestrator.route(msg)
        assert response.sender == "NewAgent"

    def test_print_trace_format(self, orchestrator, capsys):
        agent = Agent("A1", tools=[KeywordScannerTool()])
        orchestrator.register(agent)
        orchestrator.route(Message(sender="user", recipient="A1", content="error"))
        orchestrator.print_trace()
        captured = capsys.readouterr()
        assert "[Orchestrator]" in captured.out
        assert "A1" in captured.out

    def test_handle_message_returns_message(self):
        agent = Agent("A1", tools=[KeywordScannerTool()])
        msg = Message(sender="user", recipient="A1", content="error in system")
        response = agent.handle_message(msg)
        assert isinstance(response, Message)
        assert response.metadata["classification"] == "issue"
        assert response.metadata["tool_used"] == "KeywordScannerTool"
