from app.core.config import Settings, settings
from app.llm.base import LLMProvider
from app.llm.mock_provider import MockLLMProvider
from app.llm.sparkx2_provider import SparkX2Provider


def create_llm_provider(config: Settings = settings) -> LLMProvider:
    if config.llm_provider.lower() in {"sparkx2", "spark-x2", "spark"}:
        token = config.spark_x2_token
        if token:
            return SparkX2Provider(
                api_token=token,
                base_url=config.spark_x2_base_url,
                model=config.spark_x2_model,
                timeout_seconds=config.spark_x2_timeout_seconds,
            )
    return MockLLMProvider()
