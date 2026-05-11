class MockLLMProvider:
    def complete(self, prompt: str) -> str:
        return f"mock response for: {prompt[:40]}"

