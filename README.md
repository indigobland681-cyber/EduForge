# 智学工坊 EduForge

面向《人工智能导论》课程的个性化学习资源生成与多智能体辅导平台。

## 首版目标

- 对话式建立学生画像。
- 多智能体生成学习资源。
- 自动规划个性化学习路径。
- 小测评驱动画像更新。
- mock 模式完整演示。

## 技术栈

- 前端：React + Vite + TypeScript
- 后端：FastAPI + Pydantic
- 测试：pytest + Vitest + Testing Library
- 图标：Lucide
- Markdown 渲染：react-markdown

## 当前实现状态

当前分支提供可运行的 mock 演示版：

- 后端内置《人工智能导论》课程知识库，文件位于 `backend/app/knowledge/ai_intro_course.json`。
- 后端通过 `LearningOrchestrator` 串联 6 个智能体，返回一次完整生成结果。
- 前端直接进入三栏工作台，后端不可用时自动使用 `frontend/src/data/demo.ts` 兜底数据。
- 前端测评区展示题目和解析入口；答题提交流程已在后端预留 API，前端尚未做交互式提交。
- 星火等真实大模型 provider 只保留接口形态，首版默认使用 mock 结果。

## 本地运行

后端：

```bash
cd backend
python -m pip install -e .
python -m uvicorn app.main:app --reload --port 8000
```

前端：

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

浏览器打开 `http://127.0.0.1:5173`。

前端默认请求 `http://127.0.0.1:8000`。如果后端未启动，页面会自动展示演示数据。

## 测试

后端：

```bash
cd backend
python -m pytest -v
```

前端：

```bash
cd frontend
npm test -- --run
```

## 演示闭环

1. 学生通过自然语言描述学习基础、目标和约束。
2. 系统生成结构化学习画像。
3. 多智能体协作生成讲解、思维导图、练习题、拓展阅读和代码实验。
4. 系统生成个性化学习路径。
5. 前端展示测评题目与解析入口；后端提供测评提交接口用于后续接入交互式答题。

## 文档索引

- [架构说明](docs/architecture.md)
- [API 集成指南](docs/integration-guide.md)
- [运行手册](docs/runbook.md)
- [交接说明](docs/handoff.md)
- [赛题要求对齐矩阵](docs/competition-alignment.md)
- [系统开发说明书](docs/system-development-spec.md)
- [测试说明书](docs/test-report.md)
- [开源依赖、AI 工具与协议说明](docs/licenses-and-tools.md)
- [前端设计系统](docs/design-system/MASTER.md)
