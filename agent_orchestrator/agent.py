from agent_orchestrator.memory import Memory
from agent_orchestrator.models import Message


class Agent:
    def __init__(self, name: str, tools=None, memory=None):
        self.name = name
        self.state = "idle"
        self._current_input = None
        self._current_classification = None
        self._tools = tools or []
        self._selected_tool = None
        self._memory = memory or Memory()

    def register_tool(self, tool) -> None:
        self._tools.append(tool)

    def perceive(self, input_data: str) -> None:
        self.state = "perceiving"
        self._current_input = input_data
        self._memory.store({"input": input_data})

    def decide(self) -> str:
        self.state = "deciding"

        if "error" in self._current_input.lower():
            self._current_classification = "issue"
        else:
            self._current_classification = "normal"

        # Escalation: check last 3 memory entries for repeated issues
        recent = self._memory.recall(3)
        issue_count = sum(
            1 for e in recent if e.get("classification") == "issue"
        )
        if self._current_classification == "issue" and issue_count >= 2:
            self._current_classification = "critical"

        # Update the most recent memory entry with final classification
        if self._memory.size > 0:
            self._memory.recall(1)[0]["classification"] = self._current_classification

        # Select matching tool
        self._selected_tool = None
        for tool in self._tools:
            if tool.matches(self._current_classification):
                self._selected_tool = tool
                break
            # Also match "critical" to tools that match "issue"
            if (
                self._current_classification == "critical"
                and tool.matches("issue")
            ):
                self._selected_tool = tool
                break

        return self._current_classification

    def act(self) -> str:
        self.state = "acting"

        if self._selected_tool:
            result = self._selected_tool.execute(self._current_input)
            action = f"[{self._selected_tool.name}] {result}"
        elif self._current_classification in ("issue", "critical"):
            action = f"Flagged issue in input: {self._current_input}"
        else:
            action = f"Processed normal input: {self._current_input}"

        self.state = "idle"
        return action

    def run(self, input_data: str) -> dict:
        self.perceive(input_data)
        classification = self.decide()
        action = self.act()
        return {
            "input": input_data,
            "classification": classification,
            "action": action,
        }

    # --- Assignment 4 additions ---

    def capabilities(self) -> list[str]:
        return [tool.name for tool in self._tools]

    def input_schema(self) -> dict:
        return {"type": "text", "description": f"Input data for {self.name}"}

    def handle_message(self, message: Message) -> Message | None:
        result = self.run(message.content)

        metadata = {
            "classification": result["classification"],
            "action": result["action"],
        }
        if self._selected_tool:
            metadata["tool_used"] = self._selected_tool.name

        # If critical, forward to ReviewerAgent
        recipient = message.sender
        if result["classification"] == "critical":
            recipient = "ReviewerAgent"

        return Message(
            sender=self.name,
            recipient=recipient,
            content=result["action"],
            metadata=metadata,
        )
