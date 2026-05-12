# 智学工坊 EduForge

面向大学生的 AI 学习辅助系统 MVP。当前示范学科为《数据结构》，支持多轮对话构建学习画像，并围绕课程讲解、思维导图、题库、代码辅导和项目实操五种模式提供引导式学习。

## 项目架构设计

后端采用 FastAPI 分层结构：

- `api/`：REST 与流式接口路由
- `services/`：聊天编排、画像更新、模式生成、推荐问题、安全检查
- `repositories/`：SQLite 单用户演示存储
- `models/`：Pydantic 数据模型
- `llm/`：统一 LLM Provider，支持 Spark-X2 与 mock fallback
- `llm/prompts/`：聊天、画像、推荐、题库、导图、代码、项目案例 Prompt 模板

前端采用 React + TypeScript + Vite，界面参考 ChatGPT Web 的深色工作台：左侧历史和模式切换，中间聊天与模式结果，右侧学习画像。

## 目录结构

```text
backend/app/
  api/
  core/
  knowledge/
  llm/
  models/
  repositories/
  services/
frontend/src/
  api/
  data/
  features/learning/
  styles/
```

## 核心功能

- 多轮对话更新 `LearningProfile`
- 五大模式：课程讲解、思维导图、题库、编写代码、项目实操案例
- 每轮回答生成“猜你想问”
- `/api/chat/stream` 支持 SSE 流式输出
- SQLite 存储画像、会话、消息、题目、答题记录
- 内容安全检查与不确定性提示
- Spark-X2 优先，失败或无密钥时 mock fallback

## API

- `POST /api/chat`
- `POST /api/chat/stream`
- `GET /api/conversations`
- `GET /api/conversations/{id}`
- `GET /api/profile/{user_id}`
- `POST /api/profile/update`
- `POST /api/recommendations`
- `POST /api/quiz/generate`
- `POST /api/quiz/submit`
- `POST /api/mindmap/generate`
- `POST /api/code/explain`
- `POST /api/project/generate`

旧版演示接口 `/api/generate`、`/api/assessment/submit` 仍保留，便于兼容已有测试和演示资料。

## Spark-X2 配置

复制 `backend/.env.example` 为 `backend/.env`，填入真实密钥：

```env
LLM_PROVIDER=sparkx2
SPARK_X2_API_PASSWORD=your_api_password
SPARK_X2_BASE_URL=https://spark-api-open.xf-yun.com/x2/
SPARK_X2_MODEL=spark-x
SQLITE_PATH=data/eduforge.db
```

`backend/.env` 已被 `.gitignore` 忽略，不要把真实密钥写入 `.env.example` 或文档。

## 本地运行

后端：

```powershell
cd backend
python -m pip install -e .
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

前端：

```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

访问 `http://127.0.0.1:5173`。

## 测试

```powershell
cd backend
python -m pytest -v

cd frontend
npm test -- --run
npm run build
```

## 后续优化建议

- 增加用户登录和多用户隔离
- 将 SQLite 切换为 PostgreSQL
- 增加课程资料上传与向量检索
- 增加错题本专页和学习报告导出
- 增加教师端题库与课程知识图谱管理
