import os
from pathlib import Path

from pydantic import BaseModel


def _load_local_env() -> None:
    backend_dir = Path(__file__).resolve().parents[2]
    project_dir = backend_dir.parent
    for env_path in (project_dir / ".env", backend_dir / ".env"):
        if not env_path.exists():
            continue
        for line in env_path.read_text(encoding="utf-8").splitlines():
            item = line.strip()
            if not item or item.startswith("#") or "=" not in item:
                continue
            key, value = item.split("=", 1)
            os.environ.setdefault(key.strip().lstrip("\ufeff"), value.strip().strip('"').strip("'"))


class Settings(BaseModel):
    app_name: str = "EduForge"
    llm_provider: str = "mock"
    sqlite_path: str = "data/eduforge.db"
    spark_x2_api_password: str | None = None
    spark_x2_api_key: str | None = None
    spark_x2_api_secret: str | None = None
    spark_x2_base_url: str = "https://spark-api-open.xf-yun.com/x2/"
    spark_x2_model: str = "spark-x"
    spark_x2_timeout_seconds: float = 30.0

    @property
    def spark_x2_token(self) -> str | None:
        if self.spark_x2_api_password:
            return self.spark_x2_api_password
        if self.spark_x2_api_key and self.spark_x2_api_secret:
            return f"{self.spark_x2_api_key}:{self.spark_x2_api_secret}"
        return None

    @classmethod
    def from_env(cls) -> "Settings":
        _load_local_env()
        return cls(
            app_name=os.getenv("APP_NAME", "EduForge"),
            llm_provider=os.getenv("LLM_PROVIDER", "mock"),
            sqlite_path=os.getenv("SQLITE_PATH", "data/eduforge.db"),
            spark_x2_api_password=os.getenv("SPARK_X2_API_PASSWORD"),
            spark_x2_api_key=os.getenv("SPARK_X2_API_KEY"),
            spark_x2_api_secret=os.getenv("SPARK_X2_API_SECRET"),
            spark_x2_base_url=os.getenv("SPARK_X2_BASE_URL", "https://spark-api-open.xf-yun.com/x2/"),
            spark_x2_model=os.getenv("SPARK_X2_MODEL", "spark-x"),
            spark_x2_timeout_seconds=float(os.getenv("SPARK_X2_TIMEOUT_SECONDS", "30")),
        )


settings = Settings.from_env()
