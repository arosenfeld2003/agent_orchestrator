from abc import ABC, abstractmethod


class Tool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    def execute(self, data: str) -> dict:
        ...

    @abstractmethod
    def matches(self, classification: str) -> bool:
        ...
