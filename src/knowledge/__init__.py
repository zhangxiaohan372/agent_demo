from pathlib import Path
from typing import Optional, Tuple, Union

from src.knowledge.models import TextChunk, Document, KnowledgePoint, Question
from src.knowledge.loaders import load_document, BaseLoader, MarkdownLoader, PdfLoader, DocxLoader
from src.knowledge.chunker import Chunker
from src.knowledge.doc_store import DocStore
from src.knowledge.point_store import PointStore


def process_and_store(
    input_source: Union[str, Path],
    db_path: Optional[Union[str, Path]] = None,
    max_chunk_size: Optional[int] = None,
    chunk_overlap: Optional[int] = None,
    doc_id: Optional[str] = None,
) -> Tuple[str, int]:
    """一键执行便捷函数（纯程序化，无需 agent）：
    1. 按扩展名加载文档（.md/.pdf/.docx/.txt 等）为纯文本
    2. 智能切分与规范编号
    3. 存入原始文档库（raw_docs.db）
    """
    content, doc_type, filename = load_document(input_source)

    chunker = Chunker(max_chunk_size=max_chunk_size, chunk_overlap=chunk_overlap)
    final_doc_id, chunks = chunker.chunk(
        content=content,
        doc_id=doc_id,
        doc_type=doc_type,
        filename=filename,
    )

    store = DocStore(db_path=db_path)
    count = store.save_document(doc_id=final_doc_id, chunks=chunks, filename=filename, doc_type=doc_type)

    return final_doc_id, count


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
