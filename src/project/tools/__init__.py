"""
工具模块 - 提供各种工具函数
"""
from langchain_tavily import TavilySearch
import os


def create_search_tool(max_results: int = 3, topics: list = None):
    """创建搜索工具"""
    if topics is None:
        topics = ["recipe", "cooking"]
    
    return TavilySearch(
        max_results=max_results,
        topics=topics,
    )
