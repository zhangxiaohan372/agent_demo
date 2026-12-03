from pathlib import Path

from src.knowledge.loaders.base import BaseLoader


class PdfLoader(BaseLoader):
    """PDF 文档加载器：提取每页文本并拼接"""
    extensions = (".pdf",)
    doc_type = "pdf"

    def load(self, path: Path) -> str:
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(pages)
