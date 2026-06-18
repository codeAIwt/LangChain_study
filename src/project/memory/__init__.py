"""
记忆模块 - 管理对话历史和状态
"""
import sqlite3
import os
from langgraph.checkpoint.sqlite import SqliteSaver


def get_memory_connection(db_path: str = "resources/checkpointer.db"):
    """获取数据库连接"""
    # 确保目录存在
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    return conn


def initialize_memory(db_path: str = "resources/checkpointer.db"):
    """初始化记忆存储器"""
    conn = get_memory_connection(db_path)
    return SqliteSaver(conn)
