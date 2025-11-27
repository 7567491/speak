"""
AI分析服务模块
使用Kimi API进行友商活动分析
"""

__version__ = "0.1.0"

from .client import KimiClient
from .analyzer import ActivityAnalyzer
from .prompts import PromptTemplates

__all__ = ["KimiClient", "ActivityAnalyzer", "PromptTemplates"]
