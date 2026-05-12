import asyncio
import json

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.models.schemas import ChatRequest, ChatResponse
from app.repositories.sqlite_store import SQLiteStore
from app.services.chat_service import ChatService

router = APIRouter(prefix="/api")


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    return ChatService().chat(request)


@router.post("/chat/stream")
def chat_stream(request: ChatRequest):
    async def event_stream():
        service = ChatService()
        context = service.prepare_chat(request)
        yield _sse({"type": "status", "content": "正在连接模型并生成回答..."})

        await asyncio.sleep(0.01)

        chunks: list[str] = []
        if not context.safety.passed:
            content = "这个请求包含不适合学习场景的内容，我不能继续生成。可以换成课程概念、代码解释或练习题请求。"
            chunks.append(content)
            yield _sse({"type": "chunk", "content": content})
            await asyncio.sleep(0.01)
        else:
            try:
                for chunk in service.llm_provider.stream_complete(context.prompt or ""):
                    chunks.append(chunk)
                    yield _sse({"type": "chunk", "content": chunk})
                    await asyncio.sleep(0.01)
            except Exception:
                content = "模型调用失败：请检查星火 X2 凭证、网络连接或服务状态后重试。"
                chunks = [content]
                yield _sse({"type": "chunk", "content": content})
                await asyncio.sleep(0.01)

        answer = "".join(chunks).strip() or "模型返回了空内容，请稍后重试或换一个更具体的问题。"
        result = service.finalize_chat(request, context, answer)
        yield _sse({"type": "final", "response": result.model_dump(mode="json")})
        await asyncio.sleep(0.01)
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


def _sse(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


@router.get("/conversations")
def conversations(user_id: str = "demo-user"):
    return {"items": SQLiteStore().list_conversations(user_id)}


@router.get("/conversations/{conversation_id}")
def conversation_detail(conversation_id: str):
    return {"id": conversation_id, "messages": SQLiteStore().get_messages(conversation_id)}
