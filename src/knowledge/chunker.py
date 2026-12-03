from typing import List, Optional
import re

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from src.config import settings
from src.knowledge.models import TextChunk


class Chunker:
    """基于 LangChain 标准切分器构建的文档分块器（纯程序化，不依赖 agent）

    特性：
    1. 基于 MarkdownHeaderTextSplitter 实现 Markdown 标题层级感知与面包屑路径提取
    2. 基于 RecursiveCharacterTextSplitter 实现滑动重叠窗口控制与二级切分
    3. 输出对齐 t_material_paragraph（chunk_index / content / word_count / title_path）
    """

    def __init__(
        self,
        max_chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
        min_chunk_size: Optional[int] = None,
    ):
        self.max_chunk_size = max_chunk_size or settings.default_max_chunk_size
        self.chunk_overlap = chunk_overlap or settings.default_chunk_overlap
        self.min_chunk_size = min_chunk_size or settings.default_min_chunk_size

        self.headers_to_split_on = [
            ("#", "H1"),
            ("##", "H2"),
            ("###", "H3"),
            ("####", "H4"),
            ("#####", "H5"),
            ("######", "H6"),
        ]
        self.markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=self.headers_to_split_on,
            strip_headers=False,
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.max_chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", ". ", "! ", "? ", " ", ""],
        )

    def chunk(
        self,
        content: str,
        doc_type: str = "auto",
        filename: str = "",
    ) -> List[TextChunk]:
        """将文本切分为分段列表（对齐 t_material_paragraph）"""
        if doc_type == "auto":
            is_md = filename.endswith((".md", ".markdown")) or self._is_markdown(content)
            doc_type = "markdown" if is_md else "text"

        if doc_type == "markdown":
            raw_docs = self._chunk_markdown(content)
        else:
            raw_docs = self._chunk_plain_text(content)

        chunks: List[TextChunk] = []
        for idx, doc in enumerate(raw_docs):
            text = doc.page_content.strip()
            if not text or len(text) < self.min_chunk_size:
                continue

            title_path = [
                doc.metadata[k]
                for k in ["H1", "H2", "H3", "H4", "H5", "H6"]
                if k in doc.metadata and doc.metadata[k]
            ]

            chunks.append(
                TextChunk(
                    chunk_index=idx,
                    content=text,
                    word_count=len(text),
                    title_path=title_path,
                )
            )

        return chunks

    def _is_markdown(self, text: str) -> bool:
        """粗略判断是否包含常见 Markdown 语法"""
        patterns = [
            r"^#{1,6}\s+",
            r"^```[\w]*\n",
            r"\[.*?\]\(.*?\)",
            r"^\s*[-*+]\s+",
            r"^\s*\d+\.\s+",
        ]
        return any(re.search(p, text, re.MULTILINE) for p in patterns)

    def _chunk_markdown(self, text: str):
        """Markdown 标题层级切分 + 递归二级切分"""
        header_splits = self.markdown_splitter.split_text(text)
        return self.text_splitter.split_documents(header_splits)

    def _chunk_plain_text(self, text: str):
        """纯文本递归切分"""
        return self.text_splitter.create_documents([text])
