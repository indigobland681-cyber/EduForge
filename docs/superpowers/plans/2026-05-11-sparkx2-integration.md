# Spark-X2 Integration Implementation Plan

> **For AI agents:** implement with TDD. Keep the existing mock provider as the default so the demo remains runnable without credentials.

**Goal:** Connect the backend to iFlytek Spark-X2 through the official HTTP/OpenAI-compatible chat completions API.

**Architecture:** Add a focused Spark-X2 provider behind the existing `LLMProvider` protocol, select it through a small factory using environment settings, and inject it into `ResourceAgent`. If Spark-X2 credentials are absent or the provider fails during generation, keep the existing template output as a stable fallback.

**Tech stack:** FastAPI, Pydantic, httpx, pytest.

---

### Task 1: Provider and configuration tests

**Files:**
- Create: `backend/tests/test_sparkx2_provider.py`
- Modify: `backend/app/core/config.py`
- Create: `backend/app/llm/sparkx2_provider.py`
- Create: `backend/app/llm/factory.py`

- [ ] Write failing tests for Spark-X2 HTTP request shape, credential fallback, and provider factory behavior.
- [ ] Run `pytest tests/test_sparkx2_provider.py -v` and confirm the tests fail because the provider/factory do not exist.
- [ ] Implement the minimum provider/config/factory code.
- [ ] Re-run the focused tests until green.

### Task 2: Resource generation integration

**Files:**
- Modify: `backend/app/agents/resource_agent.py`
- Modify: `backend/app/services/orchestrator.py`
- Create: `backend/tests/test_resource_agent_llm.py`

- [ ] Write a failing test proving `ResourceAgent` uses injected LLM output for `explanation_markdown`.
- [ ] Inject the factory-created provider into `LearningOrchestrator.create_demo()`.
- [ ] Preserve the existing deterministic resource bundle as the fallback path.
- [ ] Run focused backend tests until green.

### Task 3: Documentation and verification

**Files:**
- Modify: `README.md`
- Modify: `docs/runbook.md`
- Modify: `docs/integration-guide.md`

- [ ] Document `.env` variables for `APIpassword` and `api_key:api_secret`.
- [ ] Run the full backend pytest suite.
- [ ] Report exactly which credentials the user should place locally.
