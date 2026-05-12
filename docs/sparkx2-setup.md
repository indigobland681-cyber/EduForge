# Spark-X2 Setup

EduForge keeps `mock` as the default LLM mode so the demo can run without external credentials. To call iFlytek Spark-X2 for generated explanation documents, create `backend/.env` or project-root `.env`.

Recommended `APIpassword` setup:

```env
LLM_PROVIDER=sparkx2
SPARK_X2_API_PASSWORD=your_api_password
SPARK_X2_BASE_URL=https://spark-api-open.xf-yun.com/x2/
SPARK_X2_MODEL=spark-x
```

Alternative `api_key` and `api_secret` setup:

```env
LLM_PROVIDER=sparkx2
SPARK_X2_API_KEY=your_api_key
SPARK_X2_API_SECRET=your_api_secret
SPARK_X2_BASE_URL=https://spark-api-open.xf-yun.com/x2/
SPARK_X2_MODEL=spark-x
```

Notes:

- `SPARK_X2_API_PASSWORD` takes priority when both forms are configured.
- The backend reads `.env` from the project root and `backend/.env`.
- `.env` is ignored by git.
- If credentials are missing, EduForge uses `MockLLMProvider`.
- If Spark-X2 fails during resource generation, `ResourceAgent` falls back to the deterministic local template.

Smoke test after starting the backend:

```bash
curl -X POST http://127.0.0.1:8000/api/generate \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"我想复习机器学习，概率基础比较弱\"}"
```
