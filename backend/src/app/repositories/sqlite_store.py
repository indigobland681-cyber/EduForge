import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.core.database import get_database_path
from app.models.schemas import ChatMessage, ConversationSummary, LearningProfile, QuizQuestion


class SQLiteStore:
    def __init__(self, path: Path | None = None):
        self.path = path or get_database_path()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _init_schema(self) -> None:
        with self._connect() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS profiles (
                    user_id TEXT PRIMARY KEY,
                    data TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS quiz_questions (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    data TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS quiz_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    question_id TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    is_correct INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def get_profile(self, user_id: str) -> LearningProfile:
        with self._connect() as db:
            row = db.execute("SELECT data FROM profiles WHERE user_id = ?", (user_id,)).fetchone()
        if not row:
            profile = LearningProfile(user_id=user_id)
            self.save_profile(profile)
            return profile
        return LearningProfile.model_validate_json(row["data"])

    def save_profile(self, profile: LearningProfile) -> None:
        with self._connect() as db:
            db.execute(
                """
                INSERT INTO profiles(user_id, data, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET data = excluded.data, updated_at = excluded.updated_at
                """,
                (profile.user_id, profile.model_dump_json(), self.now()),
            )

    def upsert_conversation(self, conversation_id: str, user_id: str, title: str, subject: str, mode: str) -> None:
        with self._connect() as db:
            db.execute(
                """
                INSERT INTO conversations(id, user_id, title, subject, mode, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET mode = excluded.mode, updated_at = excluded.updated_at
                """,
                (conversation_id, user_id, title, subject, mode, self.now()),
            )

    def add_message(self, conversation_id: str, message: ChatMessage) -> None:
        with self._connect() as db:
            db.execute(
                "INSERT INTO messages(conversation_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (conversation_id, message.role, message.content, self.now()),
            )

    def list_conversations(self, user_id: str = "demo-user") -> list[ConversationSummary]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT id, title, subject, mode, updated_at FROM conversations WHERE user_id = ? ORDER BY updated_at DESC",
                (user_id,),
            ).fetchall()
        return [ConversationSummary(**dict(row)) for row in rows]

    def get_messages(self, conversation_id: str) -> list[ChatMessage]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
                (conversation_id,),
            ).fetchall()
        return [ChatMessage(role=row["role"], content=row["content"]) for row in rows]

    def save_questions(self, user_id: str, questions: list[QuizQuestion]) -> None:
        with self._connect() as db:
            for question in questions:
                db.execute(
                    """
                    INSERT INTO quiz_questions(id, user_id, data)
                    VALUES (?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET data = excluded.data
                    """,
                    (question.id, user_id, question.model_dump_json()),
                )

    def get_question(self, question_id: str) -> QuizQuestion | None:
        with self._connect() as db:
            row = db.execute("SELECT data FROM quiz_questions WHERE id = ?", (question_id,)).fetchone()
        return QuizQuestion.model_validate_json(row["data"]) if row else None

    def save_quiz_record(self, user_id: str, question_id: str, answer: str, is_correct: bool) -> None:
        with self._connect() as db:
            db.execute(
                "INSERT INTO quiz_records(user_id, question_id, answer, is_correct, created_at) VALUES (?, ?, ?, ?, ?)",
                (user_id, question_id, answer, int(is_correct), self.now()),
            )

    def quiz_stats(self, user_id: str) -> dict[str, int]:
        with self._connect() as db:
            row = db.execute(
                "SELECT COUNT(*) AS total, SUM(is_correct) AS correct FROM quiz_records WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        total = int(row["total"] or 0)
        correct = int(row["correct"] or 0)
        return {"total": total, "correct": correct, "wrong": total - correct}
