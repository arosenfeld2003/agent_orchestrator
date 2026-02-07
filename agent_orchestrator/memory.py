class Memory:
    def __init__(self, capacity: int = 5):
        self._entries = []
        self._capacity = capacity

    def store(self, entry: dict) -> None:
        self._entries.append(entry)
        if len(self._entries) > self._capacity:
            self._entries.pop(0)

    def recall(self, n=None) -> list[dict]:
        if n is None:
            return list(self._entries)
        return list(self._entries[-n:])

    def search(self, field, value, last_n=None) -> list[dict]:
        source = self._entries if last_n is None else self._entries[-last_n:]
        return [e for e in source if e.get(field) == value]

    @property
    def size(self) -> int:
        return len(self._entries)

    def clear(self) -> None:
        self._entries.clear()
