from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Message:
    sender: str
    recipient: str
    content: str
    metadata: dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ExecutionTrace:
    timestamp: datetime
    event_type: str
    agent_name: str
    detail: str
