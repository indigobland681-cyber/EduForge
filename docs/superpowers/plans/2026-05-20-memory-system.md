# 分层记忆系统 — 实现计划

> **目标：** 实现 ChatGPT 风格的三层记忆系统（WM/SM/LTM），渐进式摘要 + 智能遗忘 + ContextBuilder 透明注入

**架构：** 新增 `ContextBuilder` 统一构建上下文，新增 `MemoryManager` 管理三层记忆生命周期，新增 `session_memory`/`long_term_memory` 表，改造 `messages` 表加 importance 字段。

**技术栈：** Python 3.11+ / FastAPI / SQLite / LangGraph / SSE

---

### 任务 1：数据库迁移 + Memory 数据模型

**文件：**
- 修改：`backend/src/app/repositories/sqlite_store.py`
- 创建：`backend/src/app/models/memory_models.py`

- [ ] **步骤 1：添加新表 + 消息升级**

在 SQLiteStore._init_schema 中新增 `sessions`, `session_memory`, `long_term_memory`, `memory_reinforcement` 表，升级 `messages` 表加 `importance` 和 `token_count` 列。

```python
# sqlite_store.py _init_schema 追加
CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL, title TEXT DEFAULT '新对话',
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
    message_count INTEGER DEFAULT 0, status TEXT DEFAULT 'active'
);
CREATE TABLE IF NOT EXISTS session_memory (
    session_id TEXT PRIMARY KEY, summary TEXT DEFAULT '', key_facts TEXT DEFAULT '[]',
    topic_stack TEXT DEFAULT '[]', updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS long_term_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
    category TEXT NOT NULL, content TEXT NOT NULL, importance REAL DEFAULT 0.5,
    frequency INTEGER DEFAULT 1, last_recalled_at TEXT, created_at TEXT NOT NULL,
    decay_factor REAL DEFAULT 1.0
);
-- messages 表加列（SQLite 不支持 ALTER ADD COLUMN IF NOT EXISTS，用 try/except）
```

- [ ] **步骤 2：创建记忆数据模型**

```python
# memory_models.py
from dataclasses import dataclass, field
import math
from datetime import datetime

@dataclass
class WorkingMemory:
    messages: list[dict] = field(default_factory=list)
    max_messages: int = 12
    current_topic: str = ""
    active_task: str | None = None

    def add(self, role: str, content: str, importance: float = 0.5):
        self.messages.append({"role": role, "content": content, "importance": importance})
        if len(self.messages) > self.max_messages:
            return self.messages.pop(0)  # 返回被移出的最旧消息

    def estimated_tokens(self) -> int:
        return sum(len(m["content"]) // 2 for m in self.messages)


@dataclass
class LongTermEntry:
    id: int | None = None
    user_id: str = "demo-user"
    category: str = "fact"
    content: str = ""
    importance: float = 0.5
    frequency: int = 1
    last_recalled_at: str = ""
    created_at: str = ""
    decay_factor: float = 1.0

    def apply_decay(self, now: datetime):
        created = datetime.fromisoformat(self.created_at) if self.created_at else now
        days = (now - created).days
        strength = 1.0 + self.importance * 4.0
        retention = math.exp(-max(0, days) / strength)
        recalled = datetime.fromisoformat(self.last_recalled_at) if self.last_recalled_at else now
        recall_days = (now - recalled).days
        recall_boost = math.exp(-max(0, recall_days) / 7.0) * 0.3
        freq_bonus = min(0.3, self.frequency * 0.05)
        self.decay_factor = round(min(1.0, retention + recall_boost + freq_bonus), 3)
        return self.decay_factor


class TokenBudget:
    MODEL_MAX = 4096
    RESPONSE_RESERVE = 900
    @classmethod
    def available(cls): return cls.MODEL_MAX - cls.RESPONSE_RESERVE
```

- [ ] **步骤 3：运行测试**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -q
```

- [ ] **步骤 4：Commit**

---

### 任务 2：ContextBuilder + MemoryManager

**文件：**
- 创建：`backend/src/app/services/context_builder.py`

- [ ] **步骤 1：创建 ContextBuilder**

```python
class ContextBuilder:
    def __init__(self, store):
        self.store = store

    def build(self, session_id: str, user_id: str, current_message: str) -> list[dict]:
        wm = self._load_working_memory(session_id)
        sm = self._load_session_memory(session_id)
        ltm = self._load_relevant_ltm(user_id)

        messages = []
        # System
        system_msg = "你是 EduForge AI 学习伙伴..."  # 已有
        messages.append({"role": "system", "content": system_msg})

        # Session context (透明注入)
        if sm.get("summary"):
            context = f"[上下文] {sm['summary']}"
            if sm.get("key_facts"):
                facts = json.loads(sm["key_facts"])
                context += f"\n[当前学习状态] {'; '.join(f['fact'] for f in facts[-3:])}"
            messages.append({"role": "system", "content": context})

        # LTM context
        if ltm:
            ltm_text = "[长期学习画像] " + "; ".join(
                f"{e['content']}" for e in ltm if e.get("importance", 0) > 0.5
            )[:400]
            messages.append({"role": "system", "content": ltm_text})

        # Working memory
        for m in wm[-10:]:
            messages.append({"role": m["role"], "content": m["content"]})

        # Current
        messages.append({"role": "user", "content": current_message})
        return messages

    def _load_working_memory(self, session_id: str) -> list[dict]:
        rows = self.store.get_recent_messages(session_id, limit=12)
        return [{"role": r["role"], "content": r["content"]} for r in rows]

    def _load_session_memory(self, session_id: str) -> dict:
        return self.store.get_session_memory(session_id) or {}

    def _load_relevant_ltm(self, user_id: str) -> list[dict]:
        return self.store.get_active_ltm(user_id)
```

- [ ] **步骤 2：消息重要性评分**

在 `ContextBuilder` 中添加：

```python
@staticmethod
def score_importance(message: str, role: str) -> float:
    if role == "system": return 0.5
    score = 0.3
    learning_words = ["不会", "不懂", "怎么", "为什么", "讲讲", "解释", "错", "链表", "栈", "树", "代码"]
    casual_words = ["你好", "谢谢", "再见", "天气", "哈哈"]
    if any(w in message for w in learning_words): score += 0.3
    if any(w in message for w in casual_words): score -= 0.15
    if len(message) > 20: score += 0.1
    return min(1.0, max(0.1, score))
```

- [ ] **步骤 3：Commit**

---

### 任务 3：渐进式摘要 + 存储层方法

**文件：**
- 修改：`backend/src/app/repositories/sqlite_store.py`
- 修改：`backend/src/app/services/context_builder.py`

- [ ] **步骤 1：SQLiteStore 添加记忆方法**

```python
def get_recent_messages(self, session_id: str, limit: int = 12):
    with self._connect() as db:
        rows = db.execute(
            "SELECT role, content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?",
            (session_id, limit)
        ).fetchall()
    return [dict(r) for r in reversed(rows)]

def get_session_memory(self, session_id: str) -> dict | None:
    with self._connect() as db:
        row = db.execute("SELECT * FROM session_memory WHERE session_id=?", (session_id,)).fetchone()
    return dict(row) if row else None

def upsert_session_memory(self, session_id: str, summary: str, key_facts: str, now: str):
    with self._connect() as db:
        db.execute("""INSERT INTO session_memory(session_id, summary, key_facts, topic_stack, updated_at)
            VALUES(?,?,?,'[]',?) ON CONFLICT(session_id) DO UPDATE SET summary=excluded.summary, key_facts=excluded.key_facts, updated_at=excluded.updated_at""",
            (session_id, summary, key_facts, now))

def get_active_ltm(self, user_id: str, min_importance: float = 0.3) -> list[dict]:
    with self._connect() as db:
        rows = db.execute(
            "SELECT * FROM long_term_memory WHERE user_id=? AND importance>=? ORDER BY importance DESC LIMIT 10",
            (user_id, min_importance)
        ).fetchall()
    return [dict(r) for r in rows]

def upsert_ltm(self, user_id: str, category: str, content: str, importance: float, now: str):
    with self._connect() as db:
        existing = db.execute(
            "SELECT id, frequency FROM long_term_memory WHERE user_id=? AND category=? AND content=?",
            (user_id, category, content)
        ).fetchone()
        if existing:
            db.execute(
                "UPDATE long_term_memory SET importance=MAX(importance,?), frequency=frequency+1, last_recalled_at=?, decay_factor=1.0 WHERE id=?",
                (importance, now, existing["id"])
            )
        else:
            db.execute(
                "INSERT INTO long_term_memory(user_id,category,content,importance,last_recalled_at,created_at) VALUES(?,?,?,?,?,?)",
                (user_id, category, content, importance, now, now)
            )
        db.commit()
```

- [ ] **步骤 2：渐进式摘要方法**

在 `ContextBuilder` 中添加：

```python
SUMMARY_PROMPT = """将以下对话压缩为JSON摘要。

已有摘要：{old_summary}
新增消息：{new_messages}

只输出JSON：{"summary":"≤80字概述","key_facts":[{"fact":"...", "importance":0.8}],"current_topic":"..."}"""

def maybe_summarize(self, session_id: str) -> bool:
    count = self.store.get_message_count(session_id)
    if count % 8 != 0 or count == 0:
        return False
    old = self.store.get_session_memory(session_id)
    new_msgs = self.store.get_recent_messages(session_id, limit=8)
    prompt = self.SUMMARY_PROMPT.format(
        old_summary=old.get("summary", "") if old else "",
        new_messages="\n".join(f"{m['role']}: {m['content'][:100]}" for m in new_msgs)
    )
    try:
        result = self.llm.complete(prompt)
        data = json.loads(result.lstrip("```json").rstrip("```").strip())
        self.store.upsert_session_memory(session_id, data["summary"], json.dumps(data.get("key_facts", [])), self.store.now())
    except Exception:
        pass
    return True
```

- [ ] **步骤 3：Commit**

---

### 任务 4：集成到 orchestrator + chat_service

**文件：**
- 修改：`backend/src/app/services/langgraph_orchestrator.py`
- 修改：`backend/src/app/services/chat_service.py`

- [ ] **步骤 1：orchestrator 使用 ContextBuilder**

在 `LangGraphLearningOrchestrator.__init__` 中初始化 `ContextBuilder`。
在 `_load_context` 中调用 `context_builder.build()` 代替手动拼 prompt。

- [ ] **步骤 2：chat_service 每条消息后更新记忆**

在 `chat_service.chat()` 和 `stream_chat()` 的消息保存后，调用 `context_builder.score_importance()` 评分并存储。

- [ ] **步骤 3：消息数满 8 条时触发摘要**

在 `_postprocess` 中调用 `context_builder.maybe_summarize(session_id)`。

- [ ] **步骤 4：运行全量测试**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -q
cd .worktrees/mvp/frontend && npx vitest run
```

- [ ] **步骤 5：Commit**
