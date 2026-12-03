from pathlib import Path

from src.knowledge.loaders.base import BaseLoader


class DocxLoader(BaseLoader):
    """DOCX（Word）文档加载器：提取段落文本"""
    extensions = (".docx",)
    doc_type = "docx"

    def load(self, path: Path) -> str:
        import docx

        document = docx.Document(str(path))
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)
