from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class TextChunk:
    """分块数据结构（对应 t_material_paragraph）"""
    chunk_index: int                          # 段落序号（从 0 开始）
    content: str                              # 段落文本内容
    word_count: int                           # 段落字数
    title_path: List[str] = field(default_factory=list)  # Markdown 标题面包屑


@dataclass
class Document:
    """文档元数据模型（对应 t_material）"""
    id: int                                   # 资料 ID
    title: str                                # 资料名称
    file_name: str                            # 原始文件名
    word_count: int                           # 总字数
    status: str                               # UPLOADED/EXTRACTING/READY/FAILED
    paragraph_count: int                      # 段落数
    created_at: Optional[str] = None


@dataclass
class KnowledgePoint:
    """知识点模型（对应 t_knowledge_point，扩展 content/keywords）"""
    id: int = 0                               # 知识点 ID（入库前为 0）
    material_id: int = 0                      # 所属资料 ID
    name: str = ""                            # 知识点名称
    content: str = ""                         # 知识点描述
    keywords: List[str] = field(default_factory=list)  # 关键词
    created_at: Optional[str] = None


@dataclass
class Question:
    """题库题目模型（阶段4使用）"""
    id: int = 0
    question: str = ""
    answer: str = ""
    knowledge_point_id: int = 0               # 关联知识点
    created_at: Optional[str] = None
