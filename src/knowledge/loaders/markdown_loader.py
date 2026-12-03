from pathlib import Path

from src.knowledge.loaders.base import BaseLoader


class MarkdownLoader(BaseLoader):
    """Markdown 文档加载器（含纯文本兜底）"""
    extensions = (".md", ".markdown", ".txt")
    doc_type = "markdown"

    def load(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")
