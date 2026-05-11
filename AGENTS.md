# EduForge 协作说明

## 项目状态

- 当前 MVP 分支：`codex/eduforge-mvp`
- 课程范围：《人工智能导论》
- 当前实现：mock 演示闭环，不依赖真实大模型 API Key。
- 前端地址：`http://127.0.0.1:5173`
- 后端地址：`http://127.0.0.1:8000`

## 关键文档

- `README.md`：项目介绍、运行和测试命令。
- `docs/architecture.md`：架构、数据流和当前限制。
- `docs/integration-guide.md`：API 使用说明。
- `docs/runbook.md`：运行、验证和故障处理。
- `docs/handoff.md`：已完成内容、验证记录和剩余工作。
- `docs/competition-alignment.md`：赛题要求、当前覆盖情况和缺口优先级。
- `docs/system-development-spec.md`：系统开发说明书。
- `docs/test-report.md`：测试说明书。
- `docs/licenses-and-tools.md`：开源依赖、AI 工具和协议说明。
- `docs/design-system/MASTER.md`：前端 Swiss 设计系统。

## 常用命令

后端测试：

```bash
cd backend
python -m pytest -v
```

前端测试：

```bash
cd frontend
npm test -- --run
```

前端构建：

```bash
cd frontend
npm run build
```

## 开发约定

- 默认使用 mock 模式，真实大模型 provider 只能作为可选增强。
- 不要把真实 API Key 或个人配置写入仓库。
- 前端遵循 `docs/design-system/MASTER.md`，使用 Swiss 网格、`#002FA7` 主强调色和 Lucide 图标。
- 后端核心入口是 `backend/app/services/orchestrator.py`。
- 课程知识库当前是 `backend/app/knowledge/ai_intro_course.json`。
- 前端 API 失败时回退到 `frontend/src/data/demo.ts`。

## 当前限制

- 前端测评区只展示题目和解析入口，尚未接入交互式提交。
- 前端 API 地址固定为 `http://127.0.0.1:8000`。
- 没有数据库持久化、用户登录、教师端或真实向量检索。
- 赛题要求文档来自项目根目录 `比赛要求.txt`，后续变更需同步 `docs/competition-alignment.md`。
