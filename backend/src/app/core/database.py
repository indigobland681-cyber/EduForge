from pathlib import Path

from app.core.config import settings


def get_database_path() -> Path:
    path = Path(settings.sqlite_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
