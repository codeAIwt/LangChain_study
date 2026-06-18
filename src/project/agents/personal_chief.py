"""
私厨 Agent 示例代码

注意：此文件仅供学习参考，实际使用请通过 API 调用
请使用 main.py 启动服务，然后通过 /api/chat/stream 端点进行交互
"""
from dotenv import load_dotenv
import os

load_dotenv()

from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from prompts import PERSONAL_CHEF_SYSTEM_PROMPT
from memory import initialize_memory
from tools import create_search_tool


def create_agent_example():
    """创建 Agent 示例（仅供参考，实际使用请通过 API）"""
    # 初始化模型
    model = init_chat_model(
        model="qwen3.6-flash",
        model_provider="openai",
        base_url=os.getenv("DASHSCOPE_BASE_URL"),
        api_key=os.getenv("DASHSCOPE_API_KEY"),
    )
    
    # 初始化搜索工具
    search = create_search_tool(max_results=3, topics=["recipe", "cooking"])
    
    # 初始化记忆
    checkpointer = initialize_memory()
    
    # 创建 Agent
    agent = create_agent(
        model=model,
        tools=[search],
        system_prompt=PERSONAL_CHEF_SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    
    return agent
