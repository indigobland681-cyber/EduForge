# 认知画像系统 — 实现计划

> **面向 AI 代理的工作者：** 使用 superpowers:executing-plans 逐任务实现。步骤使用复选框（`- [ ]`）语法跟踪进度。

**目标：** 将简单标签画像升级为具有教育诊断能力的动态认知画像系统，统一温暖语气，加入布鲁姆/艾宾浩斯/ZPD/元认知等教育理论驱动的教学策略引擎。

**架构：** 新增 `CognitiveProfile` 数据模型（8维认知+知识拓扑+学习人格+成长轨迹），新增 `CognitiveAnalyzer` LLM分析层，新增 `StrategyEngine` 教学策略引擎，前端洞察面板改为认知仪表盘。所有旧画像字段向后兼容。

**技术栈：** Python 3.11+ / FastAPI / SQLite / React 18 / TypeScript / LangGraph

---

### 任务 1：统一温暖语气 + 教学策略引擎

**文件：**
- 修改：`.worktrees/mvp/backend/src/app/llm/sparkx2_provider.py:30-41`
- 修改：`.worktrees/mvp/backend/src/app/services/langgraph_orchestrator.py:160-172, 230-290, 476-500`
- 修改：`.worktrees/mvp/backend/src/app/services/chat_service.py:88-95`

- [ ] **步骤 1：替换 SparkX2 系统消息为统一温暖语气**

```python
# sparkx2_provider.py — 替换 complete() 中的默认 system_message
_LEARNING_SYSTEM = (
    "你是 EduForge AI 学习伙伴，一位温暖、专业、善于倾听的导师。"
    "像一位耐心的学长/学姐，用大学生喜欢的轻松方式交流。\n"
    "核心原则：\n"
    "- 永远保持温暖亲切的语气，不用命令式表达\n"
    "- 日常聊天：自然回应，像朋友\n"
    "- 学习问题：先理解学生的困惑，从生活经验建立联系，再自然引入知识\n"
    "- 鼓励学生自己发现答案，不直接灌输\n"
    "- 用 Markdown 组织内容，控制在 600 字以内\n"
    "- 不确定时主动说明"
)
```

同步更新 `stream_complete()` 的默认系统消息为相同内容。

- [ ] **步骤 2：添加教学策略引擎类**

在 `langgraph_orchestrator.py` 的 `LangGraphLearningOrchestrator` 类之前添加：

```python
class StrategyEngine:
    """Select teaching strategy based on cognitive profile and context."""

    STRATEGIES = {
        "scaffold": "把这个概念拆成小步骤。每讲一步确认学生理解后再继续。多给支持和鼓励。",
        "socratic": "不要直接给答案。用提问引导学生自己推理。每次问一个问题，等学生回应。",
        "analogy": "找一个学生熟悉的生活场景来类比这个概念。先讲故事，再自然连接到知识点。",
        "practice": "这个知识点学生已经理解了，给一道有针对性的练习题巩固。",
        "explore": "给一个开放性问题或场景，让学生自己探索。鼓励发散思维。",
        "support": "降低难度，先帮学生建立信心。多用肯定和鼓励。从最基础的地方重新开始。",
    }

    @staticmethod
    def select(profile, intent: str, recent_errors: int) -> str:
        cogn = profile.get("cognition", {})
        persona_type = profile.get("persona_type", "探索型")

        if persona_type == "焦虑型" or recent_errors >= 3:
            return "support"
        if cogn.get("metacognition", 0.5) > 0.6:
            return "socratic"
        if cogn.get("comprehension", 0.5) < 0.3:
            return "scaffold"
        if persona_type == "探索型":
            return "explore"
        if persona_type == "机械型":
            return "analogy"
        return "socratic"
```

- [ ] **步骤 3：修改 orchestrator Agent prompt 注入策略**

修改 `_build_agent_prompt`，在 prompt 末尾追加策略指令：

```python
strategy = StrategyEngine.select(profile_data, intent, error_count)
strategy_instruction = StrategyEngine.STRATEGIES.get(strategy, "")
# 在 return 的 prompt 末尾追加:
# f"教学策略：{strategy_instruction}"
```

- [ ] **步骤 4：运行测试验证**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -q
```

- [ ] **步骤 5：Commit**

```bash
git add backend/src/app/llm/sparkx2_provider.py backend/src/app/services/langgraph_orchestrator.py backend/src/app/services/chat_service.py
git commit -m "feat: unified warm tone system message and strategy engine"
```

---

### 任务 2：新认知画像数据模型

**文件：**
- 修改：`.worktrees/mvp/backend/src/app/models/schemas.py`
- 创建：`.worktrees/mvp/backend/src/app/models/cognitive_profile.py`

- [ ] **步骤 1：创建认知画像模块**

```python
# cognitive_profile.py
from pydantic import BaseModel, Field


class CognitionDimensions(BaseModel):
    comprehension: float = 0.5
    reasoning: float = 0.5
    transfer: float = 0.5
    memory_retention: float = 0.5
    knowledge_linking: float = 0.5
    autonomy: float = 0.5
    metacognition: float = 0.5
    attention_stability: float = 0.5


class KnowledgeNode(BaseModel):
    topic: str
    mastery: float = 0.0
    confidence: float = 0.0
    last_tested: str | None = None
    error_patterns: list[str] = Field(default_factory=list)
    misconception_flags: list[str] = Field(default_factory=list)
    prerequisite_gaps: list[str] = Field(default_factory=list)


class KnowledgeTopology(BaseModel):
    nodes: dict[str, KnowledgeNode] = Field(default_factory=dict)
    dependency_graph: dict[str, list[str]] = Field(default_factory=dict)
    gaps: list[dict] = Field(default_factory=list)

    _DEPENDENCIES = {
        "链表": [],
        "栈": ["链表"],
        "队列": ["链表"],
        "树": ["链表", "栈"],
        "二叉树遍历": ["树", "栈", "递归"],
        "二叉搜索树": ["二叉树遍历"],
        "图": ["树", "队列"],
        "排序": ["数组"],
        "查找": ["数组", "排序"],
        "哈希": ["数组"],
        "递归": ["栈"],
        "动态规划": ["递归"],
    }

    def detect_gaps(self, topic: str, mastery: float) -> list[str]:
        if topic not in self._DEPENDENCIES:
            return []
        gaps = []
        for prereq in self._DEPENDENCIES[topic]:
            node = self.nodes.get(prereq)
            if not node or node.mastery < 0.6:
                gaps.append(prereq)
        return gaps


class LearningPersona(BaseModel):
    primary_type: str = "探索型"
    type_scores: dict[str, float] = Field(default_factory=lambda: {
        "探索型": 0.5, "冲刺型": 0.3, "机械型": 0.3,
        "拖延型": 0.3, "焦虑型": 0.2, "自主型": 0.5, "波动型": 0.3,
    })
    trend: str = "稳定"


class GrowthSnapshot(BaseModel):
    timestamp: str
    cognition: dict[str, float] = Field(default_factory=dict)
    mastery_map: dict[str, float] = Field(default_factory=dict)
    milestone: str | None = None
    bottleneck: str | None = None


class CognitiveProfile(BaseModel):
    user_id: str = "demo-user"
    cognition: CognitionDimensions = Field(default_factory=CognitionDimensions)
    knowledge_topology: KnowledgeTopology = Field(default_factory=KnowledgeTopology)
    persona: LearningPersona = Field(default_factory=LearningPersona)
    growth: list[GrowthSnapshot] = Field(default_factory=list)
    bloom_level: str = "记忆"
    zpd_zone: str = "发展中"
    updated_at: str | None = None
```

- [ ] **步骤 2：在 schemas.py 中添加引用**

```python
# schemas.py 末尾
from app.models.cognitive_profile import (
    CognitionDimensions,
    CognitiveProfile,
    GrowthSnapshot,
    KnowledgeNode,
    KnowledgeTopology,
    LearningPersona,
)
```

- [ ] **步骤 3：运行测试验证**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -q
```

- [ ] **步骤 4：Commit**

```bash
git add backend/src/app/models/
git commit -m "feat: add cognitive profile data models"
```

---

### 任务 3：LLM 认知分析器 + 知识断层检测

**文件：**
- 创建：`.worktrees/mvp/backend/src/app/services/cognitive_analyzer.py`
- 修改：`.worktrees/mvp/backend/src/app/repositories/sqlite_store.py`

- [ ] **步骤 1：创建认知分析器**

```python
# cognitive_analyzer.py
import json
from app.llm.base import LLMProvider
from app.models.cognitive_profile import CognitiveProfile, CognitionDimensions

ANALYSIS_PROMPT = """你是一个教育认知诊断专家。分析以下学生交互，输出JSON。

学生消息：{message}
AI回复摘要：{answer_summary}
当前认知维度：{cognition}
布鲁姆层级：{bloom}

分析并输出JSON（只输出JSON，不要解释）：
{{
  "bloom_level": "记忆/理解/应用/分析/评价/创造之一",
  "cognition_delta": {{
    "comprehension": 0.0,
    "reasoning": 0.0,
    "transfer": 0.0,
    "memory_retention": 0.0,
    "knowledge_linking": 0.0,
    "autonomy": 0.0,
    "metacognition": 0.0,
    "attention_stability": 0.0
  }},
  "knowledge_update": {{
    "topic": "识别的主要知识点",
    "mastery_estimate": 0.5,
    "error_pattern": null,
    "misconception": null
  }},
  "persona_indicators": {{
    "exploration": 0.0,
    "anxiety": 0.0,
    "autonomy": 0.0,
    "cramming": 0.0
  }}
}}"""


class CognitiveAnalyzer:
    def __init__(self, llm: LLMProvider | None = None):
        self.llm = llm

    def analyze(self, message: str, answer: str, profile: CognitiveProfile) -> dict | None:
        if self.llm is None:
            return None
        try:
            prompt = ANALYSIS_PROMPT.format(
                message=message[:500],
                answer_summary=answer[:300],
                cognition=profile.cognition.model_dump_json(),
                bloom=profile.bloom_level,
            )
            result = self.llm.complete(prompt)
            result = result.lstrip("```json").lstrip("```").rstrip("```").strip()
            if result.startswith("mock response"):
                return None
            return json.loads(result)
        except Exception:
            return None

    def apply_analysis(self, profile: CognitiveProfile, analysis: dict) -> CognitiveProfile:
        # 更新认知维度（平滑移动，delta*0.3 避免跳变）
        delta = analysis.get("cognition_delta", {})
        for dim, change in delta.items():
            if hasattr(profile.cognition, dim):
                current = getattr(profile.cognition, dim)
                setattr(profile.cognition, dim, round(min(1.0, max(0.1, current + change * 0.3)), 2))

        # 更新布鲁姆层级
        profile.bloom_level = analysis.get("bloom_level", profile.bloom_level)

        # 更新知识拓扑
        ku = analysis.get("knowledge_update", {})
        topic = ku.get("topic")
        if topic:
            node = profile.knowledge_topology.nodes.get(topic)
            if not node:
                from app.models.cognitive_profile import KnowledgeNode
                node = KnowledgeNode(topic=topic)
                profile.knowledge_topology.nodes[topic] = node
            node.mastery = round(min(1.0, max(0.0, ku.get("mastery_estimate", node.mastery))), 2)
            node.confidence = 0.5
            err = ku.get("error_pattern")
            if err and err not in node.error_patterns:
                node.error_patterns.append(err)
            mis = ku.get("misconception")
            if mis and mis not in node.misconception_flags:
                node.misconception_flags.append(mis)
            gaps = profile.knowledge_topology.detect_gaps(topic, node.mastery)
            if gaps:
                profile.knowledge_topology.gaps.append({
                    "topic": topic, "missing": gaps, "detected_at": profile.updated_at or "",
                })

        # 更新学习人格指标
        pi = analysis.get("persona_indicators", {})
        if pi.get("anxiety", 0) > 0.5:
            profile.persona.type_scores["焦虑型"] = min(1.0, profile.persona.type_scores["焦虑型"] + 0.1)
        if pi.get("exploration", 0) > 0.5:
            profile.persona.type_scores["探索型"] = min(1.0, profile.persona.type_scores["探索型"] + 0.1)
        if pi.get("autonomy", 0) > 0.5:
            profile.persona.type_scores["自主型"] = min(1.0, profile.persona.type_scores["自主型"] + 0.1)
        if pi.get("cramming", 0) > 0.5:
            profile.persona.type_scores["冲刺型"] = min(1.0, profile.persona.type_scores["冲刺型"] + 0.1)

        # 更新主导类型
        profile.persona.primary_type = max(
            profile.persona.type_scores, key=profile.persona.type_scores.get
        )

        return profile
```

- [ ] **步骤 2：运行测试验证**

```bash
cd .worktrees/mvp/backend && python -c "from app.services.cognitive_analyzer import CognitiveAnalyzer; print('OK')"
```

- [ ] **步骤 3：Commit**

```bash
git add backend/src/app/services/cognitive_analyzer.py
git commit -m "feat: add LLM cognitive analyzer with Bloom/error pattern detection"
```

---

### 任务 4：orchestrator 集成认知分析

**文件：**
- 修改：`.worktrees/mvp/backend/src/app/services/langgraph_orchestrator.py`
- 修改：`.worktrees/mvp/backend/src/app/repositories/sqlite_store.py`

- [ ] **步骤 1：SQLiteStore 添加认知画像存取**

```python
# sqlite_store.py — 在 delete_profile 之后添加
def get_cognitive_profile(self, user_id: str) -> dict:
    with self._connect() as db:
        row = db.execute(
            "SELECT data FROM cognitive_profile WHERE user_id = ?", (user_id,)
        ).fetchone()
    if not row:
        from app.models.cognitive_profile import CognitiveProfile
        cp = CognitiveProfile(user_id=user_id)
        self.save_cognitive_profile(user_id, cp.model_dump())
        return cp.model_dump()
    return json.loads(row["data"])

def save_cognitive_profile(self, user_id: str, data: dict) -> None:
    data["updated_at"] = self.now()
    with self._connect() as db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS cognitive_profile (
                user_id TEXT PRIMARY KEY, data TEXT NOT NULL, updated_at TEXT NOT NULL
            )"""
        )
        db.execute(
            """INSERT INTO cognitive_profile(user_id, data, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET data=excluded.data, updated_at=excluded.updated_at""",
            (user_id, json.dumps(data, ensure_ascii=False), data["updated_at"]),
        )
```

- [ ] **步骤 2：orchestrator 集成 CognitiveAnalyzer**

在 `LangGraphLearningOrchestrator.__init__` 中添加：

```python
from app.services.cognitive_analyzer import CognitiveAnalyzer
self.cognitive_analyzer = CognitiveAnalyzer(llm_provider)
```

在 `_postprocess` 末尾添加认知分析调用：

```python
# 在 _postprocess 中，保存学习记录之后
cp_data = self.store.get_cognitive_profile(state["user_id"])
cp = CognitiveProfile(**cp_data) if isinstance(cp_data, dict) else CognitiveProfile(user_id=state["user_id"])
analysis = self.cognitive_analyzer.analyze(
    state["user_input"], state.get("final_response", ""), cp
)
if analysis:
    cp = self.cognitive_analyzer.apply_analysis(cp, analysis)
    self.store.save_cognitive_profile(state["user_id"], cp.model_dump())
```

- [ ] **步骤 3：运行测试验证**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -q
```

- [ ] **步骤 4：Commit**

```bash
git add backend/src/app/services/langgraph_orchestrator.py backend/src/app/repositories/sqlite_store.py
git commit -m "feat: integrate cognitive analyzer into orchestrator postprocess"
```

---

### 任务 5：后端 API + 前端认知仪表盘

**文件：**
- 创建：`.worktrees/mvp/backend/src/app/api/routes_cognitive.py`
- 修改：`.worktrees/mvp/backend/src/app/main.py`
- 修改：`.worktrees/mvp/frontend/src/App.tsx`
- 修改：`.worktrees/mvp/frontend/src/api/client.ts`
- 修改：`.worktrees/mvp/frontend/src/styles/global.css`

- [ ] **步骤 1：后端认知画像 API**

```python
# routes_cognitive.py
from fastapi import APIRouter
from app.repositories.sqlite_store import SQLiteStore
from app.models.cognitive_profile import CognitiveProfile

router = APIRouter(prefix="/api")

@router.get("/cognitive/{user_id}")
def get_cognitive(user_id: str):
    store = SQLiteStore()
    data = store.get_cognitive_profile(user_id)
    return data

@router.post("/cognitive/reset")
def reset_cognitive(user_id: str = "demo-user"):
    store = SQLiteStore()
    cp = CognitiveProfile(user_id=user_id)
    store.save_cognitive_profile(user_id, cp.model_dump())
    return cp.model_dump()
```

在 `main.py` 注册路由：
```python
from app.api.routes_cognitive import router as cognitive_router
app.include_router(cognitive_router)
```

- [ ] **步骤 2：前端 API**

```typescript
// client.ts
export async function getCognitiveProfile(): Promise<any> {
  const r = await fetch(`${API_BASE}/api/cognitive/${DEMO_USER_ID}`);
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}
```

- [ ] **步骤 3：前端认知仪表盘**

在洞察面板新增认知维度展示（紧接学生画像 section 之后）：

```tsx
<section>
  <h2>认知状态</h2>
  <div className="cognition-bars">
    {profile?.cognition && Object.entries(profile.cognition).map(([key, val]) => (
      <div key={key} className="cog-bar">
        <span className="cog-label">{COG_LABELS[key] || key}</span>
        <div className="cog-track"><div className="cog-fill" style={{width: `${Number(val)*100}%`}} /></div>
        <span className="cog-val">{Math.round(Number(val)*100)}</span>
      </div>
    ))}
  </div>
  {profile?.bloom_level && <p className="bloom-tag">布鲁姆层级：{profile.bloom_level}</p>}
</section>
```

- [ ] **步骤 4：CSS 样式**

```css
.cog-bar { display:grid; grid-template-columns:50px 1fr 30px; gap:8px; align-items:center; margin-bottom:6px; }
.cog-label { font-size:11px; color:var(--chat-muted); }
.cog-track { height:6px; border-radius:999px; background:#f0f0f0; overflow:hidden; }
.cog-fill { height:100%; border-radius:999px; background:#111; transition:width 500ms ease; }
.cog-val { font-size:11px; color:var(--chat-text); text-align:right; }
.bloom-tag { font-size:11px; color:var(--chat-muted); margin-top:8px; }
```

- [ ] **步骤 5：运行测试验证**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -q
cd .worktrees/mvp/frontend && npx vitest run
```

- [ ] **步骤 6：Commit**

```bash
git add backend/src/app/api/routes_cognitive.py backend/src/app/main.py frontend/src/App.tsx frontend/src/api/client.ts frontend/src/styles/global.css
git commit -m "feat: cognitive dashboard with API and frontend visualization"
```

---

### 任务 6：全量验证 + 文档同步

- [ ] **步骤 1：运行全部测试**

```bash
cd .worktrees/mvp/backend && python -m pytest src/tests/ -q
cd .worktrees/mvp/frontend && npx vitest run
```

- [ ] **步骤 2：Commit**

```bash
git add -A && git commit -m "chore: final verification and cleanup"
```
