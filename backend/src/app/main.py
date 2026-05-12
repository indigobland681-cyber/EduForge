from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as legacy_router
from app.api.routes_chat import router as chat_router
from app.api.routes_code import router as code_router
from app.api.routes_mindmap import router as mindmap_router
from app.api.routes_profile import router as profile_router
from app.api.routes_project import router as project_router
from app.api.routes_quiz import router as quiz_router
from app.api.routes_recommendations import router as recommendations_router
from app.core.config import settings

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(profile_router)
app.include_router(recommendations_router)
app.include_router(quiz_router)
app.include_router(mindmap_router)
app.include_router(code_router)
app.include_router(project_router)
app.include_router(legacy_router)
