import os
from pathlib import Path
from typing import Optional, Tuple, Union

from src.knowledge.models import TextChunk, Document, KnowledgePoint, Question
from src.knowledge.loaders import load_document, BaseLoader, MarkdownLoader, PdfLoader, DocxLoader
from src.knowledge.chunker import Chunker
from src.knowledge.doc_store import DocStore
from src.knowledge.point_store import PointStore


def process_and_store(
    input_source: Union[str, Path],
    user_id: int = 1,
    course_id: int = 1,
    max_chunk_size: Optional[int] = None,
    chunk_overlap: Optional[int] = None,
) -> Tuple[int, int]:
    """一键执行便捷函数（纯程序化，无需 agent）：
    1. 按扩展名加载文档（.md/.pdf/.docx/.txt 等）为纯文本
    2. 智能切分
    3. 存入 MySQL t_material + t_material_paragraph，返回 (material_id, 段落数)
    """
    content, doc_type, filename = load_document(input_source)

    chunker = Chunker(max_chunk_size=max_chunk_size, chunk_overlap=chunk_overlap)
    chunks = chunker.chunk(content=content, doc_type=doc_type, filename=filename)

    title = os.path.splitext(filename)[0] or filename
    store = DocStore()
    material_id = store.save_document(
        title=title,
        file_name=filename,
        content=content,
        chunks=chunks,
        user_id=user_id,
        course_id=course_id,
    )

    return material_id, len(chunks)


__all__ = [
    "TextChunk",
    "Document",
    "KnowledgePoint",
    "Question",
    "BaseLoader",
    "MarkdownLoader",
    "PdfLoader",
    "DocxLoader",
    "load_document",
    "Chunker",
    "DocStore",
    "PointStore",
    "process_and_store",
]
