# EduForge 运行手册

## 1. 环境要求

- Python 3.11 或更高版本
- Node.js 20 或更高版本
- npm

当前代码不需要数据库服务、向量数据库或大模型 API Key。

## 2. 安装依赖

后端：

```bash
cd backend
python -m pip install -e .
```

前端：

```bash
cd frontend
npm install
```

## 3. 启动服务

后端：

```bash
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

前端：

```bash
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

访问 `http://127.0.0.1:5173`。

## 4. 验证命令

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

API 冒烟：

```bash
curl -X POST http://127.0.0.1:8000/api/generate \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"我想复习机器学习，概率基础比较弱。\"}"
```

## 5. 常见问题

### 前端页面没有后端数据

检查后端是否运行在 `http://127.0.0.1:8000`。如果后端不可用，前端会自动展示 demo 数据，这是预期兜底行为。

### Windows 上 `python` 命令不可用

使用实际 Python 可执行文件运行相同命令，例如：

```bash
<python.exe> -m pytest -v
```

### 前端构建产生 `tsconfig.tsbuildinfo`

该文件是 TypeScript 构建缓存，已被 `.gitignore` 忽略。

### 真实大模型没有输出

当前 MVP 没有接入真实星火 provider。`backend/app/llm/base.py` 和 `backend/app/llm/mock_provider.py` 只提供接口形态与 mock 实现。

