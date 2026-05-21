# ChatGPT 风格上下文记忆系统 — 设计规格

日期：2026-05-20  
角色：AI系统架构师 + LLM上下文工程专家 + 多Agent对话系统设计师

---

## 一、整体记忆系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                     Prompt 拼接层                               │
│              ContextBuilder.build(session_id)                   │
│  [system_msg] + [long_term_context] + [session_summary]         │
│  + [recent_messages] + [current_query]                          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                    Context Selector                              │
│  根据 Token 预算动态选择各层记忆加载量                            │
│  target_tokens = model_max - reserved - current_message         │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                    Memory Layers                                 │
│                                                                  │
│  ┌────────────┐  ┌────────────┐  ┌──────────────────────────┐  │
│  │ Working    │  │ Session    │  │ Long-term                │  │
│  │ Memory     │  │ Memory     │  │ Memory                   │  │
│  │ (WM)       │  │ (SM)       │  │ (LTM)                    │  │
│  │            │  │            │  │                          │  │
│  │ 最近N条消息 │  │ 会话摘要   │  │ 核心能力/知识/人格        │  │
│  │ 当前主题   │  │ 关键事实   │  │ 学习目标/弱点/习惯        │  │
│  │ 待办事项   │  │ 情感轨迹   │  │ 长期知识拓扑              │  │
│  │            │  │            │  │                          │  │
│  │ 生命周期：  │  │ 生命周期：  │  │ 生命周期：               │  │
│  │ 实时       │  │ 本会话      │  │ 永久(衰减)               │  │
│  │ 容量：~2K  │  │ 容量：~4K   │  │ 容量：~8K               │  │
│  │ tokens     │  │ tokens      │  │ tokens                   │  │
│  └────────────┘  └────────────┘  └──────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                    Shared Memory Pool                      │  │
│  │  多 Agent 共享的摘要化记忆，Memory Router 控制访问权限       │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 二、SQLite 数据库结构

```sql
-- 会话元信息
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL DEFAULT '新对话',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    message_count INTEGER DEFAULT 0,
    total_tokens_used INTEGER DEFAULT 0,
    status TEXT DEFAULT 'active'  -- active / archived / deleted
);

-- 原始消息（完整保留，供摘要重建）
CREATE TABLE messages_v2 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,           -- user / assistant / system
    content TEXT NOT NULL,
    token_count INTEGER DEFAULT 0,
    importance REAL DEFAULT 0.5,  -- 0.0~1.0 重要度评分
    created_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- 会话记忆（SM）— 当前会话的摘要化状态
CREATE TABLE session_memory (
    session_id TEXT PRIMARY KEY,
    summary TEXT NOT NULL,          -- 当前会话摘要
    key_facts TEXT NOT NULL,        -- JSON: [{fact, importance, source_msg_id}]
    topic_stack TEXT NOT NULL,      -- JSON: ["当前主题", "上一个主题"]
    emotion_trace TEXT NOT NULL,    -- JSON: [{timestamp, emotion, confidence}]
    milestone_messages TEXT,        -- JSON: 重要消息的 ID 列表
    updated_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions(id)
);

-- 长期记忆条目（LTM）— 跨会话持久化
CREATE TABLE long_term_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    category TEXT NOT NULL,         -- learning / persona / goal / fact / pattern
    content TEXT NOT NULL,          -- 记忆内容（摘要化）
    importance REAL DEFAULT 0.5,   -- 基础重要度
    frequency INTEGER DEFAULT 1,   -- 被提及次数
    last_recalled_at TEXT,
    created_at TEXT NOT NULL,
    decay_factor REAL DEFAULT 1.0, -- 衰减系数（越小越接近遗忘）
    source_session_id TEXT,
    source_message_ids TEXT         -- JSON
);

-- 记忆强化日志
CREATE TABLE memory_reinforcement (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    memory_id INTEGER NOT NULL,
    session_id TEXT NOT NULL,
    reinforced_at TEXT NOT NULL,
    new_importance REAL NOT NULL,
    reason TEXT,                    -- 为什么被强化
    FOREIGN KEY (memory_id) REFERENCES long_term_memory(id)
);
```

---

## 三、Memory Schema（数据结构）

```python
class WorkingMemory:
    """工作记忆 — 当前对话窗口内的活跃信息"""
    recent_messages: list[ChatMessage]  # 最近 8~12 轮
    current_topic: str                  # 当前讨论主题
    pending_questions: list[str]        # 尚未回答的问题
    user_last_intent: str               # 上一条消息的意图
    active_task: str | None             # 当前进行的任务
    # 容量控制: 最多保留 12 条消息，超出时最旧的消息移入 SessionMemory

class SessionMemory:
    """会话记忆 — 本次对话的摘要化记忆"""
    summary: str                        # LLM 生成的渐进式摘要
    key_facts: list[KeyFact]            # 提取的关键事实
    topic_trace: list[str]              # 话题变化轨迹
    emotion_curve: list[EmotionPoint]   # 情感变化
    milestone_ids: list[int]            # 重要消息的 ID（用于快速回溯）
    compressed_history: str             # 旧消息的压缩版本
    # 更新: 每 8 轮触发一次摘要更新
    # 容量: 摘要限制在 500 tokens 内

class LongTermMemory:
    """长期记忆 — 跨会话的学习画像 + 关键事实"""
    entries: list[MemoryEntry]
    # MemoryEntry 字段:
    #   category: learning | persona | goal | fact | pattern
    #   content: 摘要化的记忆文本
    #   importance: 0.0~1.0 由 LLM 评估
    #   frequency: 被提及次数（高 = 重要）
    #   decay_factor: 衰减系数（艾宾浩斯公式）
    #   last_recalled_at: 最近一次被引用
    #   created_at: 创建时间

class KeyFact:
    fact: str           # "学生在二叉树中序遍历上反复出错"
    importance: float   # 0.85
    evidence_count: int # 3 (被 3 轮对话证实)
```

---

## 四、Context Window 机制

### 4.1 Token 预算分配

```
MODEL_MAX_TOKENS = 4096 (模型上限)
RESERVED_FOR_RESPONSE = 900
RESERVED_FOR_SYSTEM = 200
AVAILABLE_FOR_MEMORY = 4096 - 900 - 200 = 2996

分配：
  Working Memory（最近消息）: up to 1800 tokens
  Session Memory（摘要）:    up to 600 tokens
  Long-term Memory（画像）:  up to 500 tokens
  Current Query:             剩余
```

### 4.2 ContextBuilder 拼接策略

```python
class ContextBuilder:
    def build(self, session_id: str, current_message: str) -> list[dict]:
        """
        每次请求时动态构建上下文，输出 messages 数组给 LLM。
        """
        wm = self._get_working_memory(session_id)    # 最近 8~12 条消息
        sm = self._get_session_memory(session_id)    # 摘要 + 关键事实
        ltm = self._get_relevant_ltm(session_id)     # 与当前主题相关的长期记忆

        messages = []

        # 1. System Message（角色 + 长期画像上下文）
        system_msg = self._build_system_message(ltm)
        messages.append({"role": "system", "content": system_msg})

        # 2. Session Context（摘要注入，伪装成上下文理解）
        if sm.summary and self._token_count(messages) < 2200:
            context_msg = (
                f"[之前的对话概要] {sm.summary}\n"
                f"[用户当前学习状态] {self._format_key_facts(sm.key_facts)}"
            )
            messages.append({"role": "system", "content": context_msg})

        # 3. Working Memory（最近消息）
        for msg in wm.recent_messages:
            messages.append({"role": msg.role, "content": msg.content})

        # 4. Current Query
        messages.append({"role": "user", "content": current_message})

        # 5. Token 溢出保护
        return self._trim_to_budget(messages, AVAILABLE_FOR_MEMORY)
```

### 4.3 注入方式的"自然感"

关键设计：不把记忆做成显式的 `[用户画像: ...] [历史记录: ...]` 标签堆砌，而是：

```
System: 你是 EduForge AI 学习伙伴... (角色描述)

System: [上下文] 你们正在讨论二叉树的递归遍历，之前学生提到对"递归返回条件"感到困惑。
        学生最近的学习状态：链表掌握较好，递归是当前瓶颈。
        今天的学习目标：理解二叉树前序和中序遍历。

User: 我还是不太理解中序遍历为什么要先访问左子树

Assistant: (自然地基于上述上下文回答，不需要重复学生说过的话)
```

这样上下文注入是**透明的**——AI 表现得像"记得"而不是"被塞了数据"。

---

## 五、智能遗忘机制

### 5.1 重要性评分

```python
def calculate_importance(message: Message, context: dict) -> float:
    """
    综合评分 0.0~1.0
    """
    score = 0.3  # 基础分

    # 内容维度（LLM 判断）
    if contains_learning_goal(message):      score += 0.25
    if contains_weakness_revelation(message): score += 0.20
    if contains_error_pattern(message):      score += 0.15
    if is_casual_greeting(message):          score -= 0.20
    if is_very_short(message):              score -= 0.10

    # 行为维度
    if user_repeated_topic(message, context): score += 0.20  # 反复提及
    if user_asked_follow_up(message):         score += 0.10  # 追问
    if ai_needed_clarification(message):      score += 0.10  # 需要澄清

    return min(1.0, max(0.0, score))
```

### 5.2 衰减算法

```python
def apply_decay(memory: MemoryEntry, now: datetime) -> float:
    """
    艾宾浩斯遗忘曲线 + 重要性调整
    """
    days_since_creation = (now - memory.created_at).days
    days_since_recall = (now - memory.last_recalled_at).days

    # 基础遗忘曲线: R = e^(-t/S)
    # S = 相对记忆强度（受重要性影响）
    strength = 1.0 + memory.importance * 4.0  # S ∈ [1, 5]
    retention = math.exp(-days_since_creation / strength)

    # 复习强化: 最近被回忆时减缓衰减
    recall_boost = math.exp(-days_since_recall / 7.0) * 0.3

    # 频次奖励
    frequency_bonus = min(0.3, memory.frequency * 0.05)

    return min(1.0, retention + recall_boost + frequency_bonus)


def forget_check(memory: MemoryEntry, threshold: float = 0.15) -> bool:
    """
    当 decay_factor 低于阈值时标记为遗忘
    不同类别的遗忘阈值不同:
    - learning: 0.15 (难遗忘)
    - persona: 0.10 (更难遗忘)
    - casual: 0.40 (快速遗忘)
    - pattern: 0.20
    """
    thresholds = {"learning": 0.15, "persona": 0.10, "goal": 0.12, "fact": 0.25, "pattern": 0.20}
    return memory.decay_factor < thresholds.get(memory.category, 0.25)
```

### 5.3 不同信息的遗忘速度

| 信息类型 | 遗忘速度 | 示例 |
|---------|---------|------|
| 学习弱点/错题模式 | **极慢** (S=5) | "指针边界条件总是错" |
| 学习目标 | **极慢** (S=5) | "准备期末考试" |
| 知识掌握状态 | **慢** (S=4) | "链表已掌握到85%" |
| 学习习惯/偏好 | **慢** (S=3) | "喜欢用例子理解概念" |
| 对话事实 | **中** (S=2) | "上次我们讨论了栈的应用" |
| 闲聊内容 | **快** (S=1) | "今天天气不错" |
| 问候/寒暄 | **极快** (S=0.5) | "你好" / "谢谢" |

---

## 六、摘要压缩机制

### 6.1 触发时机

```
触发条件（满足任一）：
1. 会话消息数 > 20 条
2. working_memory token 数 > 1500
3. 用户切换话题（topic change detected）
```

### 6.2 渐进式摘要 Prompt

```text
你是对话摘要专家。将以下对话压缩为结构化摘要。只输出JSON。

对话历史：
{old_summary}

新增对话：
{new_messages}

输出JSON：
{
  "summary": "一句话概述当前对话进展（≤80字）",
  "key_facts": [
    {"fact": "事实1", "importance": 0.8},
    {"fact": "事实2", "importance": 0.5}
  ],
  "current_topic": "当前主题",
  "resolved_topics": ["已解决的主题"],
  "open_questions": ["尚未解决的问题"],
  "learning_progress": {"topic": "知识点", "status": "理解中"}
}
```

### 6.3 摘要合并

旧摘要 + 新消息 → LLM 生成新摘要，替换旧摘要。

```python
def progressive_summarize(session_id: str, new_messages: list[Message]):
    old = get_session_memory(session_id)
    prompt = SUMMARY_PROMPT.format(
        old_summary=old.summary,
        new_messages=format_messages(new_messages)
    )
    result = llm.complete(prompt)
    new_summary = parse_json(result)
    update_session_memory(session_id, new_summary)
```

---

## 七、多 Agent 记忆协同

```
                    ┌──────────────────┐
                    │  Memory Router   │
                    │  (访问控制)       │
                    └────────┬─────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
   ┌────▼─────┐      ┌──────▼──────┐      ┌─────▼────┐
   │  Tutor   │      │  Diagnosis  │      │ Planner  │
   │  Agent   │      │   Agent     │      │  Agent   │
   │          │      │             │      │          │
   │ WM:读写  │      │ WM:只读     │      │ WM:只读   │
   │ SM:读写  │      │ SM:只读     │      │ SM:只读   │
   │ LTM:读   │      │ LTM:读写    │      │ LTM:读写  │
   └──────────┘      └─────────────┘      └──────────┘
```

- **Tutor Agent**: 主要对话者，读写工作记忆和会话记忆，只读长期记忆
- **Diagnosis Agent**: 分析学生错误，写入长期记忆（错题模式、断层发现）
- **Planner Agent**: 规划学习路径，读写长期记忆（目标、进度）
- **Motivation Agent**: 检测学习状态，读写长期记忆（情感、动力）

所有 Agent 通过 `MemoryRouter` 访问共享记忆池，Router 控制每个 Agent 的读写权限。

---

## 八、Token 控制策略

```python
class TokenBudget:
    MODEL_MAX = 4096
    RESPONSE_RESERVE = 900

    @classmethod
    def available(cls) -> int:
        return cls.MODEL_MAX - cls.RESPONSE_RESERVE

    @classmethod
    def allocate(cls, wm_tokens: int, sm_tokens: int, ltm_tokens: int) -> dict:
        """
        动态分配，WM 优先保证。
        """
        available = cls.available()
        allocation = {"wm": 0, "sm": 0, "ltm": 0}

        # WM 保证最低 800 tokens
        allocation["wm"] = min(wm_tokens, max(800, available * 0.6))
        remaining = available - allocation["wm"]

        # SM 保证最低 200 tokens
        allocation["sm"] = min(sm_tokens, max(200, remaining * 0.5))
        remaining -= allocation["sm"]

        # LTM 使用剩余空间
        allocation["ltm"] = min(ltm_tokens, remaining)
        return allocation
```

---

## 九、教育场景特殊记忆

### 错题强化机制

```
错题模式记忆：
- 同一知识点连续错 2 次 → importance += 0.2，标记为"薄弱点"
- 同一知识点间隔错 3 次 → importance = 0.95，标记为"知识断层"
- 错题在 7 天内被纠正 → importance -= 0.3，标记为"已改善"

知识掌握演化追踪：
- mastery 上升轨道: 0.2→0.4→0.6→0.8 → 标记"进展中"
- mastery 停滞: 连续 5 轮在 0.4~0.5 → 标记"瓶颈"
- mastery 下降: 0.8→0.5 → 标记"遗忘风险"
```

### 学习会话记忆增强

同一 session 内：
- 学生表达困惑 → importance 提升，被摘要保留
- 学生突然理解("啊我懂了!") → 标记为"突破点"，长期保留
- 学生反复问同一知识点 → 强化该知识点在 LTM 中的权重

---

## 十、与普通聊天机器人的区别

| 维度 | 普通聊天机器人 | 本系统 |
|------|--------------|--------|
| 记忆方式 | 拼接全部历史 | 分层记忆 + 动态选择 |
| 上下文增长 | 无限增长 | Token 预算 + 渐进摘要 |
| 遗忘机制 | 无（或硬截断） | 艾宾浩斯衰减 + 重要性加权 |
| 长期记忆 | 无 | 跨会话画像 + 知识演化 |
| 多 Agent | 不适用 | Memory Router + 权限控制 |
| 教育场景 | 无特殊处理 | 错题强化 + 知识断层记忆 |
| 自然感 | 显式拼接标签 | 系统消息透明注入 |

---

## 十一、比赛展示创新亮点

1. **"像人一样记忆"** — 不是数据库查询，而是分层记忆+自然衰减
2. **ChatGPT 风格的上下文注入** — 系统消息透明携带记忆，用户感知不到"拼接"
3. **教育场景记忆增强** — 错题强化、知识断层检测、学习目标持久化
4. **渐进式摘要** — 对话长了自动压缩，始终保持在 token 预算内
5. **多 Agent 共享记忆池** — 诊断 Agent 写入错题模式，Tutor Agent 自动获得教学建议
6. **艾宾浩斯遗忘驱动的记忆衰减** — 不是简单的 FIFO，而是基于教育心理学的智能遗忘
