from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "EduForge"
    llm_provider: str = "mock"


settings = Settings()

