from agent_orchestrator.tools.base import Tool

KEYWORDS = ["error", "fail", "critical", "warning", "exception"]


class KeywordScannerTool(Tool):
    @property
    def name(self) -> str:
        return "KeywordScannerTool"

    def matches(self, classification: str) -> bool:
        return classification == "issue"

    def execute(self, data: str) -> dict:
        lower = data.lower()
        found = [kw for kw in KEYWORDS if kw in lower]
        return {"found_keywords": found, "count": len(found)}
