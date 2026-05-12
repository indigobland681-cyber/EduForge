from __future__ import annotations

import json

import httpx


class SparkX2Provider:
    def __init__(
        self,
        api_token: str,
        base_url: str = "https://spark-api-open.xf-yun.com/x2/",
        model: str = "spark-x",
        timeout_seconds: float = 30.0,
        client: httpx.Client | None = None,
    ):
        self.api_token = api_token
        self.base_url = base_url.rstrip("/") + "/"
        self.model = model
        self.client = client or httpx.Client(timeout=timeout_seconds)

    def complete(self, prompt: str) -> str:
        response = self.client.post(
            self.base_url + "chat/completions",
            headers={"Authorization": f"Bearer {self.api_token}"},
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "你是智学工坊 EduForge 的课程资源生成智能体，输出准确、可教学的 Markdown。",
                    },
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
                "thinking": {"type": "disabled"},
                "max_tokens": 900,
            },
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]

    def stream_complete(self, prompt: str):
        with self.client.stream(
            "POST",
            self.base_url + "chat/completions",
            headers={"Authorization": f"Bearer {self.api_token}"},
            json={
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "你是智学工坊 EduForge 的课程学习导师，回答要准确、自然、适合大学生学习。",
                    },
                    {"role": "user", "content": prompt},
                ],
                "stream": True,
                "thinking": {"type": "disabled"},
                "max_tokens": 900,
            },
        ) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line or not line.startswith("data:"):
                    continue
                data = line.removeprefix("data:").strip()
                if data == "[DONE]":
                    break
                try:
                    payload = json.loads(data)
                except json.JSONDecodeError:
                    continue
                choice = (payload.get("choices") or [{}])[0]
                delta = choice.get("delta") or {}
                content = delta.get("content") or choice.get("message", {}).get("content")
                if content:
                    yield content
