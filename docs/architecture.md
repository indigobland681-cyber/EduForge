# EduForge 架构说明

## 1. 总览

EduForge 当前实现是一个可演示的 Web MVP。前端使用 React 工作台展示学习画像、多智能体运行、资源、路径、测评和安全校验；后端使用 FastAPI 提供课程知识库、画像抽取、多智能体编排和 mock 资源生成。

当前版本不依赖外部大模型 API。所有生成结果由规则、模板和内置知识库组合产生，保证演示稳定。

## 2. 目录结构

```text
backend/
  app/
    api/routes.py                 # REST API
    agents/                       # 6 个智能体
    core/config.py                # 应用配置
    knowledge/ai_intro_course.json# 内置课程知识库
    knowledge/repository.py       # 知识库查询
    llm/                          # mock 与真实 provider 协议
    models/schemas.py             # Pydantic 数据模型
    services/orchestrator.py      # 多智能体编排
  tests/                          # pytest 测试

frontend/
  src/
    api/client.ts                 # API 客户端，失败时回退 demo 数据
    data/demo.ts                  # 前端演示兜底数据
    features/                     # 工作台功能区
    styles/                       # Swiss 设计令牌与全局样式
```

## 3. 后端数据流

`POST /api/generate` 是核心入口。

```mermaid
flowchart LR
  A["学生自然语言输入"] --> B["画像智能体"]
  B --> C["课程理解智能体"]
  C --> D["资源生成智能体"]
  D --> E["路径规划智能体"]
  E --> F["评估反馈智能体"]
  F --> G["安全校验智能体"]
  G --> H["GenerateResponse"]
```

当前 orchestrator 通过 `LearningOrchestrator.create_demo()` 创建固定演示链路。`generate(message)` 返回：

- `profile`：学生画像。
- `run`：6 个智能体步骤。
- `resources`：5 类学习资源。
- `learning_path`：3 个学习路径节点。
- `safety`：安全校验摘要。

## 4. 智能体职责

| 智能体 | 文件 | 当前实现 |
| --- | --- | --- |
| 画像智能体 | `backend/app/agents/profile_agent.py` | 基于规则抽取知识基础、目标、薄弱点、认知风格、练习偏好和时间预算 |
| 课程理解智能体 | `backend/app/agents/course_agent.py` | 用关键词匹配课程知识库 |
| 资源生成智能体 | `backend/app/agents/resource_agent.py` | 生成讲解文档、Mermaid 文本、练习题、阅读建议和 Python 实验 |
| 路径规划智能体 | `backend/app/agents/path_agent.py` | 生成 3 节点学习路径 |
| 评估反馈智能体 | `backend/app/agents/assessment_agent.py` | 根据答案计算分数并给出薄弱点更新建议 |
| 安全校验智能体 | `backend/app/agents/safety_agent.py` | 检查引用提示和代码实验安全性 |

## 5. 前端架构

`frontend/src/App.tsx` 装配工作台。当前桌面端是三栏布局：

- 左侧：学生画像和课程章节。
- 中间：课程标题、画像对话、多智能体运行、资源标签页、测评和安全校验。
- 右侧：学习路径和当前主题。

移动端使用单列堆叠布局，不做额外移动端标签页。CSS 入口为 `frontend/src/styles/global.css`，设计令牌在 `frontend/src/styles/tokens.css`。

## 6. 数据模型

核心模型定义在 `backend/app/models/schemas.py` 与 `frontend/src/types.ts`。

主要模型：

- `StudentProfile`
- `AgentRun`
- `AgentStep`
- `ResourceBundle`
- `LearningPath`
- `SafetyReview`
- `AssessmentReport`
- `GenerateResponse`

## 7. 当前限制

- 生成结果是 mock 规则与模板，不是真实 LLM 输出。
- 前端测评区只展示题目与解析入口，尚未把答题状态提交到后端。
- 知识库是 JSON 文件，尚未接入 Chroma、FAISS、SQLite 或 PostgreSQL。
- 前端 API 地址固定为 `http://127.0.0.1:8000`。
- 没有用户登录、权限、持久化会话或教师端。

