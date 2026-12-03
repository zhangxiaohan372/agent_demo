from pathlib import Path
from typing import Optional, Tuple, Union

from src.knowledge.models import TextChunk, Document
from src.knowledge.parser import DocumentParser
from src.knowledge.store import KnowledgeStore


def process_and_store(
    input_source: Union[str, Path],
    db_path: Optional[Union[str, Path]] = None,
    max_chunk_size: Optional[int] = None,
    chunk_overlap: Optional[int] = None,
    doc_id: Optional[str] = None,
) -> Tuple[str, int]:
    """一键执行便捷函数：
    1. 判断输入是文件路径还是纯字符串内容
    2. 解析并智能切分
    3. 规范编号
    4. 存入 SQLite 库（免向量化）
    """
    input_path = Path(input_source)
    if input_path.exists() and input_path.is_file():
        filename = input_path.name
        with open(input_path, "r", encoding="utf-8") as f:
            content = f.read()
    else:
        filename = "raw_input.txt"
        content = str(input_source)

    parser = DocumentParser(max_chunk_size=max_chunk_size, chunk_overlap=chunk_overlap)
    final_doc_id, chunks = parser.parse_and_chunk(content=content, doc_id=doc_id, filename=filename)

    store = KnowledgeStore(db_path=db_path)
    count = store.save_document(doc_id=final_doc_id, chunks=chunks, filename=filename)

    return final_doc_id, count


__all__ = [
    "TextChunk",
    "Document",
    "DocumentParser",
    "KnowledgeStore",
    "process_and_store",
]
