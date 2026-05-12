class MockLLMProvider:
    def complete(self, prompt: str) -> str:
        return f"mock response for: {prompt[:40]}"

    def stream_complete(self, prompt: str):
        yield self.complete(prompt)
