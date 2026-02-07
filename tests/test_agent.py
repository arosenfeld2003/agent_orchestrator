from agent_orchestrator.agent import Agent


# --- Assignment 1 Tests ---

class TestAgentInit:
    def test_initial_state_is_idle(self, agent):
        assert agent.state == "idle"

    def test_agent_has_name(self, agent):
        assert agent.name == "TestAgent"


class TestAgentPerceive:
    def test_perceive_sets_state(self, agent):
        agent.perceive("hello")
        assert agent.state == "perceiving"

    def test_perceive_stores_input(self, agent):
        agent.perceive("some data")
        assert agent._current_input == "some data"


class TestAgentDecide:
    def test_decide_classifies_error_as_issue(self, agent):
        agent.perceive("there is an error here")
        assert agent.decide() == "issue"

    def test_decide_classifies_normal_input(self, agent):
        agent.perceive("everything is fine")
        assert agent.decide() == "normal"

    def test_decide_is_case_insensitive(self, agent):
        agent.perceive("ERROR occurred")
        assert agent.decide() == "issue"

    def test_decide_sets_state(self, agent):
        agent.perceive("test")
        agent.decide()
        assert agent.state == "deciding"


class TestAgentAct:
    def test_act_returns_action_for_issue(self, agent):
        agent.perceive("error detected")
        agent.decide()
        action = agent.act()
        assert "Flagged issue" in action

    def test_act_returns_action_for_normal(self, agent):
        agent.perceive("all good")
        agent.decide()
        action = agent.act()
        assert "Processed normal" in action

    def test_act_resets_state_to_idle(self, agent):
        agent.perceive("test")
        agent.decide()
        agent.act()
        assert agent.state == "idle"


class TestAgentRun:
    def test_run_returns_full_result(self, agent):
        result = agent.run("error in system")
        assert result["input"] == "error in system"
        assert result["classification"] == "issue"
        assert "Flagged issue" in result["action"]

    def test_run_normal_input(self, agent):
        result = agent.run("status ok")
        assert result["classification"] == "normal"
        assert "Processed normal" in result["action"]

    def test_run_multiple_inputs(self, agent):
        r1 = agent.run("error found")
        r2 = agent.run("all clear")
        assert r1["classification"] == "issue"
        assert r2["classification"] == "normal"
