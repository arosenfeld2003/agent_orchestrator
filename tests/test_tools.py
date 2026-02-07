from agent_orchestrator.agent import Agent
from agent_orchestrator.tools.keyword_scanner import KeywordScannerTool
from agent_orchestrator.tools.word_count import WordCountTool


# --- Assignment 2 Tests ---

class TestKeywordScannerTool:
    def test_name(self, keyword_scanner):
        assert keyword_scanner.name == "KeywordScannerTool"

    def test_matches_issue(self, keyword_scanner):
        assert keyword_scanner.matches("issue") is True

    def test_does_not_match_normal(self, keyword_scanner):
        assert keyword_scanner.matches("normal") is False

    def test_execute_finds_keywords(self, keyword_scanner):
        result = keyword_scanner.execute("error and critical failure")
        assert "error" in result["found_keywords"]
        assert "critical" in result["found_keywords"]
        assert result["count"] >= 2

    def test_execute_no_keywords(self, keyword_scanner):
        result = keyword_scanner.execute("everything is fine")
        assert result["found_keywords"] == []
        assert result["count"] == 0


class TestWordCountTool:
    def test_name(self, word_count):
        assert word_count.name == "WordCountTool"

    def test_matches_normal(self, word_count):
        assert word_count.matches("normal") is True

    def test_does_not_match_issue(self, word_count):
        assert word_count.matches("issue") is False

    def test_execute_counts(self, word_count):
        result = word_count.execute("hello world")
        assert result["word_count"] == 2
        assert result["char_count"] == 11


class TestAgentWithTools:
    def test_agent_selects_keyword_scanner_for_issue(self, agent_with_tools):
        result = agent_with_tools.run("error found")
        assert "KeywordScannerTool" in result["action"]

    def test_agent_selects_word_count_for_normal(self, agent_with_tools):
        result = agent_with_tools.run("all good here")
        assert "WordCountTool" in result["action"]

    def test_agent_without_tools_still_works(self):
        agent = Agent("PlainAgent")
        result = agent.run("error detected")
        assert "Flagged issue" in result["action"]

    def test_register_tool(self):
        agent = Agent("DynAgent")
        agent.register_tool(KeywordScannerTool())
        result = agent.run("error occurred")
        assert "KeywordScannerTool" in result["action"]

    def test_tool_reuse_across_agents(self):
        scanner = KeywordScannerTool()
        a1 = Agent("Agent1", tools=[scanner])
        a2 = Agent("Agent2", tools=[scanner])
        r1 = a1.run("error in a1")
        r2 = a2.run("error in a2")
        assert "KeywordScannerTool" in r1["action"]
        assert "KeywordScannerTool" in r2["action"]
