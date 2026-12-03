from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class TextChunk:
    """分段数据结构"""
    chunk_id: str                          # 全局唯一编号，如 doc_xxx#c0001
    doc_id: str                            # 所属文档 ID
    chunk_index: int                       # 文档内自增序号 (0, 1, 2...)
    content: str                           # 分段文本内容
    char_count: int                        # 字符数
    start_char: int                        # 在原文中的起始字符偏移
    end_char: int                          # 在原文中的结束字符偏移
    title_path: List[str] = field(default_factory=list)  # Markdown 标题路径，如 ["第一章", "1.1 概述"]
    metadata: Dict[str, Any] = field(default_factory=dict)  # 自定义元数据


@dataclass
class Document:
    """文档元数据模型"""
    doc_id: str
    filename: str
    doc_type: str
    char_count: int
    total_chunks: int
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
