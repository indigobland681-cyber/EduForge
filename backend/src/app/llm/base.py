from typing import Protocol


class LLMProvider(Protocol):
    def complete(self, prompt: str) -> str:
        ...

    def stream_complete(self, prompt: str):
        ...
