"""
私厨 Agent 工厂 - 创建和管理 Agent 实例
"""
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain_tavily import TavilySearch

# 加载环境变量
load_dotenv()

from prompts import PERSONAL_CHEF_SYSTEM_PROMPT
from tools import create_search_tool
from memory import initialize_memory


class AgentFactory:
    """Agent 工厂类 - 负责创建和管理 Agent 实例"""
    
    _instances = {}
    
    @classmethod
    def get_model(cls):
        """获取模型实例（单例）"""
        if not hasattr(cls, '_model'):
            cls._model = init_chat_model(
                model=os.getenv("MODEL_NAME", "qwen3.6-flash"),
                model_provider="openai",
                base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
                api_key=os.getenv("DASHSCOPE_API_KEY"),
            )
        return cls._model
    
    @classmethod
    def get_tools(cls):
        """获取工具列表"""
        return [create_search_tool(max_results=3, topics=["recipe", "cooking"])]
    
    @classmethod
    def get_agent(cls, thread_id: str):
        """获取或创建 Agent 实例（每个 thread_id 一个实例）"""
        if thread_id not in cls._instances:
            model = cls.get_model()
            tools = cls.get_tools()
            checkpointer = initialize_memory()
            
            agent = create_agent(
                model=model,
                tools=tools,
                system_prompt=PERSONAL_CHEF_SYSTEM_PROMPT,
                checkpointer=checkpointer,
            )
            cls._instances[thread_id] = agent
        
        return cls._instances[thread_id]
    
    @classmethod
    def clear_agent(cls, thread_id: str):
        """清除指定线程的 Agent"""
        if thread_id in cls._instances:
            del cls._instances[thread_id]
    
    @classmethod
    def clear_all(cls):
        """清除所有 Agent 实例"""
        cls._instances.clear()
