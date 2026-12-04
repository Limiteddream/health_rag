import json
from chat.service import ChatService
from fastapi import APIRouter
from starlette.responses import StreamingResponse
# 聊天接口，用 SSE 流式返回答案
chat_router = APIRouter()

# 聊天
@chat_router.get("/chat")
def chat(question: str, historyId: str):#问题，会话id
    def generator():
        for item in ChatService.chat(question, int(historyId)): #拿到生成器
            yield f"data: {json.dumps({'content': str(item)})}\n\n"
        yield f"data: {json.dumps({'content': '[DONE]'})}\n\n"  #SSE只能用GET请求,每个 chunk 包装成 SSE 格式 `data: {json}\n\n`
        # [DONE]结束标识，前端据此关闭连接

    return StreamingResponse(
        content=generator(),
        media_type="text/event-stream",
    )
