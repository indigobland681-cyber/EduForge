# Data Structure AI Learning MVP Implementation Plan

> **For AI agents:** implement this plan with TDD where practical. Keep Spark-X2 as the preferred real provider and retain mock fallback so the system remains demoable without credentials.

**Goal:** Rework EduForge into a runnable graduation-demo AI learning system for the Data Structures course, with five study modes, conversational profile updates, recommendations, streaming output, SQLite persistence, and a ChatGPT-like dark UI.

**Architecture:** Backend uses FastAPI routers, service modules, SQLite storage, prompt templates, and a unified LLM provider layer. Frontend uses React, TypeScript, Vite, Tailwind-compatible styling, Markdown rendering, code blocks, a mind map tree renderer, and a two-sidebar chat workspace.

**Tech stack:** FastAPI, sqlite3, httpx, pytest, React, TypeScript, Vite, Tailwind CSS, react-markdown, lucide-react.

---

### Task 1: Backend contracts, storage, and services

**Files:**
- Modify: `backend/app/models/schemas.py`
- Create: `backend/app/models/domain.py`
- Create: `backend/app/core/database.py`
- Create: `backend/app/repositories/sqlite_store.py`
- Create: `backend/app/knowledge/data_structures_course.json`
- Create: `backend/tests/test_learning_system_api.py`

- [ ] Add failing tests for `/api/chat`, `/api/profile/{user_id}`, `/api/quiz/generate`, `/api/mindmap/generate`, `/api/code/explain`, `/api/project/generate`.
- [ ] Implement SQLite-backed single-user demo storage and structured schemas.
- [ ] Verify focused tests pass.

### Task 2: Prompt templates and mode services

**Files:**
- Create: `backend/app/llm/prompts/*.py`
- Create: `backend/app/services/chat_service.py`
- Create: `backend/app/services/profile_service.py`
- Create: `backend/app/services/recommendation_service.py`
- Create: `backend/app/services/safety_service.py`
- Create: `backend/app/services/quiz_service.py`
- Create: `backend/app/services/mindmap_service.py`
- Create: `backend/app/services/code_service.py`
- Create: `backend/app/services/project_service.py`
- Create: `backend/app/services/mode_router.py`

- [ ] Implement deterministic outputs for all five modes.
- [ ] Let Spark-X2 enrich chat/course explanations when configured.
- [ ] Ensure unsafe requests are blocked and uncertain academic claims are marked.

### Task 3: API router split and streaming

**Files:**
- Create: `backend/app/api/routes_chat.py`
- Create: `backend/app/api/routes_profile.py`
- Create: `backend/app/api/routes_quiz.py`
- Create: `backend/app/api/routes_mindmap.py`
- Create: `backend/app/api/routes_code.py`
- Create: `backend/app/api/routes_project.py`
- Modify: `backend/app/main.py`
- Keep compatibility: `backend/app/api/routes.py`

- [ ] Add REST routes required by the specification.
- [ ] Add `/api/chat/stream` as SSE with incremental text chunks.
- [ ] Keep old `/api/generate` demo endpoint working for existing tests.

### Task 4: Frontend ChatGPT-style workspace

**Files:**
- Modify: `frontend/package.json`
- Modify: `frontend/src/types.ts`
- Modify: `frontend/src/api/client.ts`
- Replace: `frontend/src/App.tsx`
- Modify: `frontend/src/styles/global.css`
- Create components under `frontend/src/features/learning/`
- Update/add frontend tests.

- [ ] Build dark two-sidebar chat workspace.
- [ ] Add subject/mode switching, profile summary, recommendations, mind map renderer, quiz panel, code/project panels.
- [ ] Support streaming output and loading states.
- [ ] Keep local demo fallback.

### Task 5: Documentation and verification

**Files:**
- Modify: `README.md`
- Modify: `backend/.env.example`
- Modify: `docs/sparkx2-setup.md`

- [ ] Document architecture, directory structure, prompts, run steps, and Spark-X2 env variables.
- [ ] Run backend tests, frontend tests, and frontend build.
- [ ] Start local services or provide exact commands if a server cannot stay running.
