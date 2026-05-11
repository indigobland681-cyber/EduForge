# EduForge API 集成指南

## 1. 基本信息

- 后端默认地址：`http://127.0.0.1:8000`
- 前端默认地址：`http://127.0.0.1:5173`
- 请求与响应格式：JSON
- 认证：当前 MVP 无认证

## 2. API 速查

| 方法 | 路径 | 用途 | 当前状态 |
| --- | --- | --- | --- |
| GET | `/api/course` | 获取课程知识库摘要 | 已实现 |
| POST | `/api/profile/chat` | 提交画像对话并返回画像 | 已实现 |
| POST | `/api/generate` | 启动多智能体资源生成 | 已实现 |
| POST | `/api/assessment/submit` | 提交测评并返回评估反馈 | 已实现 |
| GET | `/api/demo/sample` | 获取固定演示样例 | 已实现 |

## 3. 生成学习资源

### 请求

```bash
curl -X POST http://127.0.0.1:8000/api/generate \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"我想复习机器学习，概率基础比较弱。\"}"
```

### 请求体

```json
{
  "message": "我想复习机器学习，概率基础比较弱。"
}
```

### 响应摘要

```json
{
  "profile": {},
  "run": {
    "steps": []
  },
  "resources": {
    "topic": "机器学习基础"
  },
  "learning_path": {
    "nodes": []
  },
  "safety": {
    "status": "passed"
  }
}
```

## 4. 获取课程知识库

```bash
curl http://127.0.0.1:8000/api/course
```

返回内置《人工智能导论》主题列表，数据来源为 `backend/app/knowledge/ai_intro_course.json`。

## 5. 提交测评

```bash
curl -X POST http://127.0.0.1:8000/api/assessment/submit \
  -H "Content-Type: application/json" \
  -d "{\"answers\":[{\"question_id\":\"q1\",\"answer\":\"评估泛化能力\"}]}"
```

当前后端会返回分数、更新后的薄弱点和反馈文案。前端尚未接入交互式答题提交。

## 6. 前端兜底行为

`frontend/src/api/client.ts` 调用 `/api/generate`。如果请求失败，前端会返回 `frontend/src/data/demo.ts` 中的演示数据，保证无后端或无 API Key 时仍能展示完整工作台。

