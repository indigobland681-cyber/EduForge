import json

import httpx

from app.core.config import Settings
from app.llm.factory import create_llm_provider
from app.llm.mock_provider import MockLLMProvider
from app.llm.sparkx2_provider import SparkX2Provider


def test_sparkx2_provider_posts_openai_compatible_chat_completion():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["authorization"] = request.headers["Authorization"]
        captured["payload"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Spark generated explanation"}}]},
        )

    provider = SparkX2Provider(
        api_token="secret-password",
        base_url="https://spark-api-open.xf-yun.com/x2/",
        model="spark-x",
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    result = provider.complete("Explain supervised learning")

    assert result == "Spark generated explanation"
    assert captured["url"] == "https://spark-api-open.xf-yun.com/x2/chat/completions"
    assert captured["authorization"] == "Bearer secret-password"
    assert captured["payload"]["model"] == "spark-x"
    assert captured["payload"]["messages"][-1]["content"] == "Explain supervised learning"
    assert captured["payload"]["thinking"] == {"type": "disabled"}
    assert captured["payload"]["max_tokens"] == 900


def test_sparkx2_provider_streams_openai_compatible_chunks():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["payload"] = json.loads(request.content)
        content = "\n\n".join(
            [
                'data: {"choices":[{"delta":{"content":"第一段"}}]}',
                'data: {"choices":[{"delta":{"content":"第二段"}}]}',
                "data: [DONE]",
                "",
            ]
        )
        return httpx.Response(200, content=content, headers={"content-type": "text/event-stream"})

    provider = SparkX2Provider(
        api_token="secret-password",
        base_url="https://spark-api-open.xf-yun.com/x2/",
        model="spark-x",
        client=httpx.Client(transport=httpx.MockTransport(handler)),
    )

    chunks = list(provider.stream_complete("Explain queues"))

    assert chunks == ["第一段", "第二段"]
    assert captured["payload"]["stream"] is True
    assert captured["payload"]["thinking"] == {"type": "disabled"}


def test_settings_prefers_api_password_and_can_build_ak_sk_token():
    password_settings = Settings(
        llm_provider="sparkx2",
        spark_x2_api_password="api-password",
        spark_x2_api_key="api-key",
        spark_x2_api_secret="api-secret",
    )
    pair_settings = Settings(
        llm_provider="sparkx2",
        spark_x2_api_key="api-key",
        spark_x2_api_secret="api-secret",
    )

    assert password_settings.spark_x2_token == "api-password"
    assert pair_settings.spark_x2_token == "api-key:api-secret"


def test_factory_falls_back_to_mock_when_sparkx2_credentials_are_missing():
    provider = create_llm_provider(Settings(llm_provider="sparkx2"))

    assert isinstance(provider, MockLLMProvider)
