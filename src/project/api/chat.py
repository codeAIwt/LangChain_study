"""
聊天 API - 处理对话请求
"""
from fastapi import APIRouter, HTTPException
from langchain.messages import HumanMessage
from agents import AgentFactory
from models.schemas import ChatRequest
from typing import Dict, Any

router = APIRouter()


@router.post("/chat/stream")
async def chat_endpoint(request: ChatRequest):
    """流式对话"""
    try:
        # 获取 Agent
        agent = AgentFactory.get_agent(request.thread_id)
        
        # 构建消息
        content = []
        if request.image_url:
            content.append({"type": "image_url", "image_url": {"url": request.image_url}})
        
        # 添加文本消息
        for msg in request.messages:
            if isinstance(msg, dict):
                if msg.get("role") == "user":
                    text_content = msg.get("content", "")
                    if isinstance(text_content, str):
                        content.append({"type": "text", "text": text_content})
                    elif isinstance(text_content, list):
                        content.extend(text_content)
        
        if not content:
            raise HTTPException(status_code=400, detail="No valid message content")
        
        message = HumanMessage(content=content)
        config = {"configurable": {"thread_id": request.thread_id}}
        
        # 调用 Agent
        result = agent.invoke({"messages": [message]}, config)
        
        # 提取响应
        if hasattr(result, 'get'):
            messages = result.get('messages', [])
            if messages:
                last_message = messages[-1]
                response_content = last_message.content if hasattr(last_message, 'content') else str(last_message)
                return {"response": response_content, "thread_id": request.thread_id}
        
        return {"response": str(result), "thread_id": request.thread_id}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@router.get("/chat/stop")
async def get_chat_message(thread_id: str):
    """获取历史记录"""
    # TODO: 实现历史记录获取
    return {"thread_id": thread_id, "messages": []}


@router.delete("/chat/stop")
async def clear_chat_message(thread_id: str):
    """清空历史记录"""
    try:
        AgentFactory.clear_agent(thread_id)
        return {"status": "success", "message": f"Thread {thread_id} cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear thread: {str(e)}")
