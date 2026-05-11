# EduForge 交接说明

## 1. 当前分支

- 工作树：`C:\Users\31247\projects\EduForge\.worktrees\mvp`
- 分支：`codex/eduforge-mvp`
- 目标：可运行的竞赛 MVP 演示闭环。
- 赛题依据：项目根目录 `比赛要求.txt`。

## 2. 已完成

- 初始化 README、`.gitignore`、后端和前端项目结构。
- 后端实现 FastAPI 应用与 5 个 API。
- 后端实现内置《人工智能导论》课程知识库。
- 后端实现 6 个智能体和 `LearningOrchestrator`。
- 前端实现 Swiss 风格三栏工作台。
- 前端实现画像、对话、智能体刻度线、资源标签页、学习路径、测评展示和安全校验摘要。
- 前端实现后端失败时的 demo 数据兜底。
- 补齐 PPT 大纲和 5 分钟演示视频脚本。
- 补齐赛题要求对齐矩阵、系统开发说明书、测试说明书、开源依赖与 AI 工具说明。

## 3. 验证记录

在 `codex/eduforge-mvp` 分支上验证：

- `cd backend && python -m pytest -v`：4 个测试通过。
- `cd frontend && npm test -- --run`：3 个测试通过。
- `cd frontend && npm run build`：构建成功。
- `POST /api/generate`：返回 `resources.topic = 机器学习基础`，并包含 6 个智能体步骤。
- `GET http://127.0.0.1:5173`：返回 HTTP 200。

## 4. 待办

- 前端接入 `/api/assessment/submit`，把测评题从展示升级为可答题交互。
- 将 API 地址改为可配置环境变量，而不是固定 `http://127.0.0.1:8000`。
- 增加智能体生成进度追踪或伪流式呈现，满足赛题避免长时间白屏等待的要求。
- 增加「教学视频脚本 / 动画分镜」资源类型，强化多模态展示。
- 增加轻量智能辅导入口，争取可选加分项。
- 接入真实星火 provider，并保留 mock 模式开关。
- 将 JSON 知识库升级为可上传资料和向量检索。
- 使用浏览器截图完成 375px、768px、1024px、1440px 响应式视觉验收。
- 决定是否将 `codex/eduforge-mvp` 合并回 `main`。

## 5. 注意事项

- 当前前端测评区只展示题目和解析入口，不会提交学生答案。
- 当前安全校验是规则检查，不是事实检索。
- 当前无数据库持久化，刷新页面会回到演示数据。
- 代码默认无 API Key 运行，不要把真实密钥写入仓库。
