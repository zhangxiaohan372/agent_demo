from pathlib import Path
from typing import Union, Tuple

from src.knowledge.loaders.base import BaseLoader
from src.knowledge.loaders.markdown_loader import MarkdownLoader
from src.knowledge.loaders.pdf_loader import PdfLoader
from src.knowledge.loaders.docx_loader import DocxLoader


# 按扩展名分派的加载器列表（顺序即优先级）
LOADERS = [PdfLoader(), DocxLoader(), MarkdownLoader()]


def load_document(source: Union[str, Path]) -> Tuple[str, str, str]:
    """加载文档为纯文本，返回 (content, doc_type, filename)。

    - 若 source 是存在的文件路径，按扩展名分派对应加载器（.pdf/.docx/.md/.markdown/.txt）；
    - 未知扩展名兜底按 UTF-8 文本读取；
    - 若 source 不是文件路径，视为已解析的字符串内容直接返回。
    """
    path = Path(source)
    if path.exists() and path.is_file():
        filename = path.name
        for loader in LOADERS:
            if loader.can_handle(filename):
                return loader.load(path), loader.doc_type, filename
        # 兜底：按 UTF-8 纯文本读取
        return path.read_text(encoding="utf-8"), "text", filename

    # 传入的是字符串内容，而非文件路径
    return str(source), "text", "raw_input.txt"


__all__ = ["BaseLoader", "MarkdownLoader", "PdfLoader", "DocxLoader", "load_document"]
