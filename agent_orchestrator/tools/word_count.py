from agent_orchestrator.tools.base import Tool


class WordCountTool(Tool):
    @property
    def name(self) -> str:
        return "WordCountTool"

    def matches(self, classification: str) -> bool:
        return classification == "normal"

    def execute(self, data: str) -> dict:
        return {"word_count": len(data.split()), "char_count": len(data)}
