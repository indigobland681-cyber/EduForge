# EduForge 测试说明书

## 1. 测试范围

本测试说明覆盖 EduForge MVP 的后端智能体、课程知识库、API、前端工作台和构建流程。

## 2. 测试环境

- 操作系统：Windows
- 后端：Python 3.12 运行时
- 前端：Node.js 24 运行时
- 后端测试框架：pytest
- 前端测试框架：Vitest + Testing Library

## 3. 后端测试

运行命令：

```bash
cd backend
python -m pytest -v
```

当前测试用例：

| 文件 | 覆盖内容 |
| --- | --- |
| `backend/tests/test_knowledge_repository.py` | 课程知识库关键词匹配 |
| `backend/tests/test_profile_agent.py` | 学生画像抽取 |
| `backend/tests/test_orchestrator.py` | 多智能体资源生成闭环 |
| `backend/tests/test_api.py` | `/api/generate` 接口 |

已验证结果：4 个测试通过。

## 4. 前端测试

运行命令：

```bash
cd frontend
npm test -- --run
```

当前测试用例：

| 文件 | 覆盖内容 |
| --- | --- |
| `frontend/src/__tests__/App.test.tsx` | 工作台关键标题渲染 |
| `frontend/src/features/agents/AgentTimeline.test.tsx` | 智能体步骤展示和生成进度条 |
| `frontend/src/features/resources/ResourceTabs.test.tsx` | 5 类资源标签展示 |
| `frontend/src/features/assessment/AssessmentPanel.test.tsx` | 答题提交与测评反馈展示 |

已验证结果：4 个测试通过。

## 5. 构建验证

运行命令：

```bash
cd frontend
npm run build
```

已验证结果：生产构建成功。

## 6. API 冒烟测试

测试接口：

```bash
POST http://127.0.0.1:8000/api/generate
```

请求示例：

```json
{
  "message": "我想复习机器学习，概率基础比较弱。"
}
```

期望结果：

- `resources.topic` 返回 `机器学习基础`。
- `run.steps` 包含 6 个智能体步骤。

已验证结果：接口返回符合预期。

## 7. 已知测试缺口

- 尚未添加浏览器截图级响应式测试。
- 尚未测试 `/api/assessment/submit` 的前端交互，因为前端尚未接入答题提交。
- 尚未测试真实大模型 provider。
- 尚未测试资料上传和向量检索。

## 8. 回归测试建议

每次改动后至少运行：

```bash
cd backend
python -m pytest -v
```

```bash
cd frontend
npm test -- --run
npm run build
```
