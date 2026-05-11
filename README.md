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
5. 学生完成测评，系统更新画像并调整后续建议。
