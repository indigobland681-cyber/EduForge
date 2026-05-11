# 开源依赖、AI 工具与协议说明

## 1. 说明

赛题要求如使用开源项目、前沿 AI 工具或 AI Coding 工具，需在提交文档显著位置标注名称、来源及相关协议要求。本文用于初赛材料整理，提交前需根据最终依赖版本再次核对。

## 2. 后端依赖

| 名称 | 用途 | 来源 | 协议 |
| --- | --- | --- | --- |
| FastAPI | Web API 框架 | https://fastapi.tiangolo.com/ | MIT |
| Pydantic | 数据模型与校验 | https://docs.pydantic.dev/ | MIT |
| Uvicorn | ASGI 服务 | https://www.uvicorn.org/ | BSD-3-Clause |
| pytest | 后端测试 | https://docs.pytest.org/ | MIT |
| httpx | FastAPI 测试客户端依赖 | https://www.python-httpx.org/ | BSD-3-Clause |

## 3. 前端依赖

| 名称 | 用途 | 来源 | 协议 |
| --- | --- | --- | --- |
| React | 前端 UI 框架 | https://react.dev/ | MIT |
| Vite | 前端构建工具 | https://vite.dev/ | MIT |
| TypeScript | 类型系统 | https://www.typescriptlang.org/ | Apache-2.0 |
| Vitest | 前端测试 | https://vitest.dev/ | MIT |
| Testing Library | 前端组件测试 | https://testing-library.com/ | MIT |
| Lucide React | 图标库 | https://lucide.dev/ | ISC |
| react-markdown | Markdown 渲染 | https://github.com/remarkjs/react-markdown | MIT |

## 4. AI 与大模型工具

| 名称 | 用途 | 当前状态 |
| --- | --- | --- |
| Mock Provider | 无 API Key 演示生成内容 | 已实现 |
| 科大讯飞星火 | 真实大模型接口预留方向 | 尚未接入 |
| Codex | AI Coding 辅助开发 | 本阶段使用，需要在最终提交材料中说明 |

## 5. 合规注意

- 最终提交前需再次检查 `frontend/package-lock.json` 和 `backend/pyproject.toml` 中的依赖版本。
- 不得提交真实 API Key、个人 Token 或私有模型访问凭证。
- 如果后续接入科大讯飞星火，需要补充接口调用说明、鉴权配置方式和使用限制。
- 赛题文本提到「开发过程中使用的其他 AI 辅助工具，需选用科大讯飞相关工具」。当前已使用 Codex 辅助开发，需在最终材料中如实说明，并评估是否需要补充科大讯飞工具链参与记录。

