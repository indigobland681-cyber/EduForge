# EduForge MVP 实现计划

> **面向 AI 代理的工作者：** 必需子技能：使用 superpowers:subagent-driven-development（推荐）或 superpowers:executing-plans 逐任务实现此计划。步骤使用复选框（`- [ ]`）语法来跟踪进度。

**目标：** 构建一个可演示的 EduForge Web MVP，完整跑通「画像建立 → 多智能体协作 → 资源生成 → 学习路径 → 测评反馈 → 画像更新」闭环。

**架构：** 前端使用 React + Vite + TypeScript，后端使用 FastAPI + Pydantic，首版数据以内置 JSON 和内存状态为主，保留 SQLite 迁移空间。大模型层先实现 mock provider，再预留星火 provider 接口。

**技术栈：** React、Vite、TypeScript、FastAPI、pytest、Vitest、Testing Library、Lucide、Markdown 渲染、Mermaid 文本预览。

---

## 执行状态

该计划已在 `codex/eduforge-mvp` 分支完成首轮执行。当前代码事实与剩余工作以 `docs/handoff.md`、`docs/architecture.md`、`docs/integration-guide.md` 和 `docs/runbook.md` 为准。本文件保留为实现过程与任务拆分参考，不再作为当前待办清单使用。

## 1. 文件结构

### 1.1 根目录

- 创建：`README.md`，项目说明、启动方式和演示流程。
- 创建：`.gitignore`，排除 Python、Node、构建产物和本地环境文件。
- 创建：`docs/design-system/MASTER.md`，前端设计系统来源，已存在。
- 创建：`docs/demo/ppt-outline.md`，初赛 PPT 大纲。
- 创建：`docs/demo/video-script.md`，5 分钟演示视频脚本。

### 1.2 后端

- 创建：`backend/pyproject.toml`，后端依赖、pytest 配置。
- 创建：`backend/app/main.py`，FastAPI 应用入口。
- 创建：`backend/app/core/config.py`，运行模式和 provider 配置。
- 创建：`backend/app/models/schemas.py`，StudentProfile、AgentRun、ResourceBundle 等 Pydantic 模型。
- 创建：`backend/app/knowledge/ai_intro_course.json`，内置《人工智能导论》知识库。
- 创建：`backend/app/knowledge/repository.py`，课程知识库读取与查询。
- 创建：`backend/app/llm/base.py`，LLM provider 协议。
- 创建：`backend/app/llm/mock_provider.py`，稳定 mock 输出。
- 创建：`backend/app/agents/profile_agent.py`，画像智能体。
- 创建：`backend/app/agents/course_agent.py`，课程理解智能体。
- 创建：`backend/app/agents/resource_agent.py`，资源生成智能体。
- 创建：`backend/app/agents/path_agent.py`，路径规划智能体。
- 创建：`backend/app/agents/assessment_agent.py`，评估反馈智能体。
- 创建：`backend/app/agents/safety_agent.py`，安全校验智能体。
- 创建：`backend/app/services/orchestrator.py`，多智能体编排。
- 创建：`backend/app/api/routes.py`，REST API。
- 创建：`backend/tests/test_knowledge_repository.py`，知识库测试。
- 创建：`backend/tests/test_profile_agent.py`，画像抽取测试。
- 创建：`backend/tests/test_orchestrator.py`，多智能体闭环测试。
- 创建：`backend/tests/test_api.py`，API 测试。

### 1.3 前端

- 创建：`frontend/package.json`，脚本和依赖。
- 创建：`frontend/vite.config.ts`，Vite 配置。
- 创建：`frontend/tsconfig.json`，TypeScript 配置。
- 创建：`frontend/index.html`，HTML 入口。
- 创建：`frontend/src/main.tsx`，React 入口。
- 创建：`frontend/src/App.tsx`，工作台页面装配。
- 创建：`frontend/src/api/client.ts`，后端 API 客户端。
- 创建：`frontend/src/types.ts`，前端共享类型。
- 创建：`frontend/src/data/demo.ts`，后端不可用时的演示兜底数据。
- 创建：`frontend/src/styles/tokens.css`，Swiss 设计令牌。
- 创建：`frontend/src/styles/global.css`，全局布局和可访问性样式。
- 创建：`frontend/src/features/profile/ProfilePanel.tsx`，学生画像侧栏。
- 创建：`frontend/src/features/chat/ProfileChat.tsx`，画像对话区。
- 创建：`frontend/src/features/agents/AgentTimeline.tsx`，智能体运行刻度线。
- 创建：`frontend/src/features/resources/ResourceTabs.tsx`，资源卡片与 Markdown 渲染。
- 创建：`frontend/src/features/path/LearningPathPanel.tsx`，学习路径。
- 创建：`frontend/src/features/assessment/AssessmentPanel.tsx`，测评反馈。
- 创建：`frontend/src/features/safety/SafetyPanel.tsx`，安全校验摘要。
- 创建：`frontend/src/__tests__/App.test.tsx`，工作台渲染测试。
- 创建：`frontend/src/features/agents/AgentTimeline.test.tsx`，智能体状态测试。
- 创建：`frontend/src/features/resources/ResourceTabs.test.tsx`，资源标签测试。

## 2. 设计系统硬约束

实现前端时必须先阅读 `docs/design-system/MASTER.md`。首版使用 Swiss 锚点：

- 背景使用 `#FFFFFF` 和 `#F7F7F8`。
- 主强调色使用 `#002FA7`。
- 字体使用 `Inter`, `Helvetica Neue`, `Arial`, `sans-serif`。
- 使用 1px 网格线和分隔线表达结构。
- 使用 Lucide 图标，不使用 emoji。
- 首屏直接进入工作台，不做营销页。
- 重复资源卡片圆角不超过 8px。
- 所有可点击元素命中区域不小于 44px × 44px。
- 375px、768px、1024px、1440px 宽度下不得出现横向滚动。

## 3. 任务拆分

### 任务 1：初始化仓库基础文件

**文件：**
- 创建：`README.md`
- 创建：`.gitignore`

- [ ] **步骤 1：编写 README**

写入项目定位、技术栈、启动命令占位和演示目标：

```markdown
# 智学工坊 EduForge

面向《人工智能导论》课程的个性化学习资源生成与多智能体辅导平台。

## 首版目标

- 对话式建立学生画像
- 多智能体生成学习资源
- 自动规划个性化学习路径
- 小测评驱动画像更新
- mock 模式完整演示
```

- [ ] **步骤 2：编写 .gitignore**

```gitignore
__pycache__/
.pytest_cache/
.venv/
.env
node_modules/
dist/
coverage/
.DS_Store
*.pyc
```

- [ ] **步骤 3：提交**

```bash
git add README.md .gitignore
git commit -m "docs(项目): 添加基础说明和忽略规则"
```

### 任务 2：建立后端数据模型与知识库

**文件：**
- 创建：`backend/pyproject.toml`
- 创建：`backend/app/models/schemas.py`
- 创建：`backend/app/knowledge/ai_intro_course.json`
- 创建：`backend/app/knowledge/repository.py`
- 创建：`backend/tests/test_knowledge_repository.py`

- [ ] **步骤 1：编写失败测试**

`backend/tests/test_knowledge_repository.py`：

```python
from app.knowledge.repository import CourseRepository


def test_find_topic_by_keyword_returns_machine_learning():
    repo = CourseRepository.from_default()

    result = repo.find_topics(["机器学习", "模型评估"])

    assert result[0].name == "机器学习基础"
    assert "模型评估" in result[0].knowledge_points
```

- [ ] **步骤 2：运行测试确认失败**

```bash
cd backend
pytest tests/test_knowledge_repository.py -v
```

预期：失败，提示 `app.knowledge.repository` 不存在。

- [ ] **步骤 3：实现模型与知识库读取**

`backend/app/models/schemas.py` 定义：

```python
from pydantic import BaseModel


class CourseTopic(BaseModel):
    id: str
    name: str
    chapter: str
    difficulty: str
    prerequisites: list[str]
    knowledge_points: list[str]
    resource_tags: list[str]
```

`backend/app/knowledge/repository.py` 实现：

```python
import json
from pathlib import Path

from app.models.schemas import CourseTopic


class CourseRepository:
    def __init__(self, topics: list[CourseTopic]):
        self.topics = topics

    @classmethod
    def from_default(cls) -> "CourseRepository":
        path = Path(__file__).with_name("ai_intro_course.json")
        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls([CourseTopic(**item) for item in payload["topics"]])

    def find_topics(self, keywords: list[str]) -> list[CourseTopic]:
        scored: list[tuple[int, CourseTopic]] = []
        for topic in self.topics:
            haystack = " ".join([topic.name, topic.chapter, *topic.knowledge_points, *topic.resource_tags])
            score = sum(1 for keyword in keywords if keyword in haystack)
            if score:
                scored.append((score, topic))
        return [topic for _, topic in sorted(scored, key=lambda item: item[0], reverse=True)]
```

- [ ] **步骤 4：运行测试确认通过**

```bash
cd backend
pytest tests/test_knowledge_repository.py -v
```

- [ ] **步骤 5：提交**

```bash
git add backend
git commit -m "feat(后端): 添加课程知识库与数据模型"
```

### 任务 3：实现画像智能体

**文件：**
- 修改：`backend/app/models/schemas.py`
- 创建：`backend/app/agents/profile_agent.py`
- 创建：`backend/tests/test_profile_agent.py`

- [ ] **步骤 1：编写失败测试**

```python
from app.agents.profile_agent import ProfileAgent


def test_extract_profile_from_student_message():
    agent = ProfileAgent()

    profile = agent.extract("我学过一点 Python，但概率论不好，想两周内复习机器学习，每周 6 小时。")

    assert profile.knowledge_level == "入门"
    assert "概率基础" in profile.weak_points
    assert "考试复习" in profile.goals
    assert profile.time_budget.hours_per_week == 6
```

- [ ] **步骤 2：运行测试确认失败**

```bash
cd backend
pytest tests/test_profile_agent.py -v
```

- [ ] **步骤 3：实现最小可用画像抽取**

使用规则 + mock，不调用真实大模型。至少识别 6 个维度。

- [ ] **步骤 4：运行测试确认通过**

```bash
cd backend
pytest tests/test_profile_agent.py -v
```

- [ ] **步骤 5：提交**

```bash
git add backend/app/models/schemas.py backend/app/agents/profile_agent.py backend/tests/test_profile_agent.py
git commit -m "feat(智能体): 实现学生画像抽取"
```

### 任务 4：实现多智能体 orchestrator

**文件：**
- 创建：`backend/app/llm/base.py`
- 创建：`backend/app/llm/mock_provider.py`
- 创建：`backend/app/agents/course_agent.py`
- 创建：`backend/app/agents/resource_agent.py`
- 创建：`backend/app/agents/path_agent.py`
- 创建：`backend/app/agents/assessment_agent.py`
- 创建：`backend/app/agents/safety_agent.py`
- 创建：`backend/app/services/orchestrator.py`
- 创建：`backend/tests/test_orchestrator.py`

- [ ] **步骤 1：编写失败测试**

```python
from app.services.orchestrator import LearningOrchestrator


def test_orchestrator_generates_complete_demo_bundle():
    orchestrator = LearningOrchestrator.create_demo()

    result = orchestrator.generate("我想两周内复习机器学习，概率基础比较弱。")

    assert len(result.run.steps) == 6
    assert result.resources.topic == "机器学习基础"
    assert len(result.resources.exercises) >= 2
    assert len(result.learning_path.nodes) >= 3
    assert result.safety.status in {"passed", "needs_review"}
```

- [ ] **步骤 2：运行测试确认失败**

```bash
cd backend
pytest tests/test_orchestrator.py -v
```

- [ ] **步骤 3：实现 6 个智能体的结构化输入输出**

每个智能体返回固定模型，并在 `AgentRun.steps` 中写入名称、状态和摘要。资源生成必须包含讲解文档、思维导图、练习题、拓展阅读和代码实验。

- [ ] **步骤 4：运行测试确认通过**

```bash
cd backend
pytest tests/test_orchestrator.py -v
```

- [ ] **步骤 5：提交**

```bash
git add backend/app/llm backend/app/agents backend/app/services backend/tests/test_orchestrator.py
git commit -m "feat(智能体): 添加多智能体编排闭环"
```

### 任务 5：实现后端 API

**文件：**
- 创建：`backend/app/main.py`
- 创建：`backend/app/core/config.py`
- 创建：`backend/app/api/routes.py`
- 创建：`backend/tests/test_api.py`

- [ ] **步骤 1：编写失败测试**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_generate_api_returns_agent_run_and_resources():
    client = TestClient(app)

    response = client.post("/api/generate", json={"message": "我想复习机器学习，概率基础比较弱。"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["run"]["steps"]
    assert payload["resources"]["topic"] == "机器学习基础"
```

- [ ] **步骤 2：运行测试确认失败**

```bash
cd backend
pytest tests/test_api.py -v
```

- [ ] **步骤 3：实现 API**

提供：

- `GET /api/course`
- `POST /api/profile/chat`
- `POST /api/generate`
- `POST /api/assessment/submit`
- `GET /api/demo/sample`

- [ ] **步骤 4：运行后端测试**

```bash
cd backend
pytest -v
```

- [ ] **步骤 5：提交**

```bash
git add backend
git commit -m "feat(后端): 提供演示所需 API"
```

### 任务 6：初始化前端项目与设计令牌

**文件：**
- 创建：`frontend/package.json`
- 创建：`frontend/vite.config.ts`
- 创建：`frontend/tsconfig.json`
- 创建：`frontend/index.html`
- 创建：`frontend/src/main.tsx`
- 创建：`frontend/src/App.tsx`
- 创建：`frontend/src/styles/tokens.css`
- 创建：`frontend/src/styles/global.css`
- 创建：`frontend/src/__tests__/App.test.tsx`

- [ ] **步骤 1：编写失败测试**

```tsx
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "../App";

describe("App", () => {
  it("renders the AI introduction workspace", () => {
    render(<App />);

    expect(screen.getByText("人工智能导论")).toBeInTheDocument();
    expect(screen.getByText("多智能体运行")).toBeInTheDocument();
  });
});
```

- [ ] **步骤 2：运行测试确认失败**

```bash
cd frontend
npm test -- --run
```

- [ ] **步骤 3：实现基础工作台骨架**

`tokens.css` 必须包含 Swiss 令牌：

```css
:root {
  --color-bg: #ffffff;
  --color-panel: #f7f7f8;
  --color-text: #111111;
  --color-muted: #5f6368;
  --color-border: #d9dde3;
  --color-accent: #002fa7;
  --color-danger: #b42318;
  --color-success: #157347;
  --font-sans: Inter, "Helvetica Neue", Arial, sans-serif;
}
```

- [ ] **步骤 4：运行测试确认通过**

```bash
cd frontend
npm test -- --run
```

- [ ] **步骤 5：提交**

```bash
git add frontend
git commit -m "feat(前端): 初始化工作台与设计令牌"
```

### 任务 7：实现前端工作台功能区

**文件：**
- 创建：`frontend/src/types.ts`
- 创建：`frontend/src/api/client.ts`
- 创建：`frontend/src/data/demo.ts`
- 创建：`frontend/src/features/profile/ProfilePanel.tsx`
- 创建：`frontend/src/features/chat/ProfileChat.tsx`
- 创建：`frontend/src/features/agents/AgentTimeline.tsx`
- 创建：`frontend/src/features/resources/ResourceTabs.tsx`
- 创建：`frontend/src/features/path/LearningPathPanel.tsx`
- 创建：`frontend/src/features/assessment/AssessmentPanel.tsx`
- 创建：`frontend/src/features/safety/SafetyPanel.tsx`
- 创建：`frontend/src/features/agents/AgentTimeline.test.tsx`
- 创建：`frontend/src/features/resources/ResourceTabs.test.tsx`

- [ ] **步骤 1：编写组件测试**

`AgentTimeline.test.tsx`：

```tsx
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { AgentTimeline } from "./AgentTimeline";

describe("AgentTimeline", () => {
  it("shows all agent steps", () => {
    render(<AgentTimeline steps={[
      { agent: "画像智能体", status: "completed", summary: "识别学习画像" },
      { agent: "安全校验智能体", status: "completed", summary: "检查生成内容" }
    ]} />);

    expect(screen.getByText("画像智能体")).toBeInTheDocument();
    expect(screen.getByText("安全校验智能体")).toBeInTheDocument();
  });
});
```

- [ ] **步骤 2：运行测试确认失败**

```bash
cd frontend
npm test -- --run
```

- [ ] **步骤 3：实现组件**

要求：

- `ProfileChat` 调用 `/api/generate`，失败时使用 `demo.ts` 数据兜底。
- `AgentTimeline` 实现 Swiss 刻度线视觉，不使用装饰性阴影。
- `ResourceTabs` 固定展示 5 类资源。
- `LearningPathPanel` 使用时间线展示节点。
- `AssessmentPanel` 提交测评后显示画像变化。
- 所有图标从 Lucide 导入。

- [ ] **步骤 4：运行前端测试**

```bash
cd frontend
npm test -- --run
```

- [ ] **步骤 5：提交**

```bash
git add frontend/src
git commit -m "feat(前端): 实现多智能体学习工作台"
```

### 任务 8：补齐演示材料

**文件：**
- 创建：`docs/demo/ppt-outline.md`
- 创建：`docs/demo/video-script.md`
- 修改：`README.md`

- [ ] **步骤 1：编写 PPT 大纲**

PPT 结构：

1. 赛题理解：不是聊天机器人，而是持续生成学习资源的多智能体系统。
2. 项目定位：智学工坊 EduForge。
3. 系统架构：画像、课程理解、资源生成、路径规划、评估反馈、安全校验。
4. 核心流程：画像到资源再到反馈闭环。
5. 演示截图：工作台、智能体刻度线、资源卡片、学习路径。
6. 技术路线：React、FastAPI、mock provider、星火接口预留。
7. 创新点与可扩展性。

- [ ] **步骤 2：编写视频脚本**

脚本按 5 分钟控制，覆盖输入学生情况、生成画像、智能体协作、资源展示、测评更新和安全校验。

- [ ] **步骤 3：更新 README 启动说明**

补充：

```bash
cd backend
uvicorn app.main:app --reload

cd frontend
npm run dev
```

- [ ] **步骤 4：提交**

```bash
git add README.md docs/demo
git commit -m "docs(演示): 添加初赛材料大纲"
```

### 任务 9：端到端验证

**文件：**
- 修改：`README.md`

- [ ] **步骤 1：运行后端测试**

```bash
cd backend
pytest -v
```

预期：全部通过。

- [ ] **步骤 2：运行前端测试**

```bash
cd frontend
npm test -- --run
```

预期：全部通过。

- [ ] **步骤 3：构建前端**

```bash
cd frontend
npm run build
```

预期：构建成功。

- [ ] **步骤 4：启动本地服务并检查页面**

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

```bash
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

使用浏览器检查：

- 375px、768px、1024px、1440px 下无横向滚动。
- 首屏直接是工作台。
- 生成资源按钮可跑完整闭环。
- 失败时能使用演示数据兜底。

- [ ] **步骤 5：提交验证说明**

```bash
git add README.md
git commit -m "docs(验证): 补充本地运行与验收说明"
```

## 4. 自检清单

- [ ] 设计规格中的所有必须交付项都有实现任务。
- [ ] 前端设计系统已纳入实现约束。
- [ ] 每个核心后端行为都有测试。
- [ ] 每个关键前端状态至少有渲染测试。
- [ ] 计划没有未完成标记或占位任务。
- [ ] mock 模式可以无 API Key 完整演示。

## 5. 执行建议

推荐使用子代理驱动开发：

1. 后端知识库与智能体由一个 worker 负责。
2. 前端工作台与设计系统由一个 worker 负责。
3. 演示材料与 README 由一个 worker 负责。

如果选择当前会话内联执行，建议按任务 1 到任务 9 顺序推进，每完成一个任务就运行对应测试并提交一次。
