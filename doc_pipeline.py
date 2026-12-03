"""
[向后兼容适配层]
该模块核心逻辑已重构并迁移至 `src/knowledge/` 模块：
- 数据结构: `src.knowledge.models`
- 解析切分: `src.knowledge.parser`
- 存储管理: `src.knowledge.store`

保留本文件以兼容原有直接从 `doc_pipeline` 导入的代码。
"""

from src.knowledge.models import TextChunk, Document
from src.knowledge.parser import DocumentParser
from src.knowledge.store import KnowledgeStore
from src.knowledge import process_and_store

__all__ = [
    "TextChunk",
    "Document",
    "DocumentParser",
    "KnowledgeStore",
    "process_and_store",
]
