from datetime import datetime

from agent_orchestrator.models import Message, ExecutionTrace


class Orchestrator:
    def __init__(self):
        self._agents = {}
        self._trace = []

    def register(self, agent) -> None:
        self._agents[agent.name] = agent

    def route(self, message: Message, max_hops: int = 5) -> Message | None:
        for _ in range(max_hops):
            agent = self._agents.get(message.recipient)
            if agent is None:
                raise ValueError(f"Unknown agent: {message.recipient}")

            self._trace.append(ExecutionTrace(
                timestamp=datetime.now(),
                event_type="message_routed",
                agent_name=agent.name,
                detail=f"Message from {message.sender} to {agent.name}",
            ))

            response = agent.handle_message(message)
            if response is None:
                return None

            # Log decision
            classification = response.metadata.get("classification", "")
            self._trace.append(ExecutionTrace(
                timestamp=datetime.now(),
                event_type="decision",
                agent_name=agent.name,
                detail=f"Classified as {classification}",
            ))

            # Log tool usage if present
            tool_used = response.metadata.get("tool_used")
            if tool_used:
                self._trace.append(ExecutionTrace(
                    timestamp=datetime.now(),
                    event_type="tool_usage",
                    agent_name=agent.name,
                    detail=f"{agent.name} → {tool_used}",
                ))

            # If the response is addressed to someone other than the original sender,
            # and that recipient is a registered agent, chain-route
            if response.recipient in self._agents and response.recipient != message.sender:
                message = response
                continue

            return response

        return response

    def broadcast(self, content: str, sender: str = "orchestrator") -> list:
        results = []
        for name, agent in self._agents.items():
            msg = Message(sender=sender, recipient=name, content=content)
            response = self.route(msg)
            results.append(response)
        return results

    def get_trace(self) -> list[ExecutionTrace]:
        return list(self._trace)

    def print_trace(self) -> None:
        for entry in self._trace:
            print(f"[Orchestrator] {entry.detail}")

    def discover(self) -> dict:
        return {
            name: {
                "capabilities": agent.capabilities(),
                "input_schema": agent.input_schema(),
            }
            for name, agent in self._agents.items()
        }
