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
    title_path: List[str] = field(default_factory=list)  # 标题路径，如 ["第一章", "1.1 概述"]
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


@dataclass
class KnowledgePoint:
    """知识点（考点）模型 —— 由提炼 agent 从文档分块中分析生成"""
    point_id: str                          # 知识点唯一编号
    title: str                             # 知识点标题（考点名）
    content: str                           # 知识点详细描述
    keywords: List[str] = field(default_factory=list)   # 关键词
    source_doc_id: str = ""                # 来源文档
    source_chunk_id: str = ""              # 来源分块
    created_at: Optional[str] = None


@dataclass
class Question:
    """题库题目模型 —— 题目 + 答案，关联知识点"""
    question_id: str                       # 题目唯一编号
    question: str                          # 题干
    answer: str                            # 答案
    point_ids: List[str] = field(default_factory=list)   # 关联的知识点
    source_doc_id: str = ""                # 来源文档（可选）
    created_at: Optional[str] = None
