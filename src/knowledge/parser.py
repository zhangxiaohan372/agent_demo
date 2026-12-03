import hashlib
import os
import re
from typing import List, Optional, Dict, Any, Tuple

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from src.config import settings
from src.knowledge.models import TextChunk


class DocumentParser:
    """基于 LangChain 标准切分器构建的文档解析与切分器

    特性：
    1. 基于 LangChain MarkdownHeaderTextSplitter 实现 Markdown 标题层级感知与面包屑路径提取
    2. 基于 LangChain RecursiveCharacterTextSplitter 实现滑动重叠窗口控制与二级切分
    3. 保留代码块完整性与精准原文字符偏移（start_char / end_char）计算
    4. 规范化全局唯一分片 ID 生成（doc_xxx#c0001）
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

        # 定义 Markdown 标题层级拆解规则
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

        # 定义 LangChain 递归文本切分器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.max_chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", ". ", "! ", "? ", " ", ""],
        )

    @staticmethod
    def compute_doc_id(content: str, filename: str = "") -> str:
        """根据文件名和内容哈希生成唯一文档 ID"""
        hasher = hashlib.sha256()
        hasher.update((filename + content).encode("utf-8"))
        hash_prefix = hasher.hexdigest()[:12]
        clean_name = re.sub(r"[^\w\-]", "_", os.path.splitext(os.path.basename(filename))[0]) if filename else ""
        return f"doc_{clean_name}_{hash_prefix}" if clean_name else f"doc_{hash_prefix}"

    def parse_and_chunk(
        self,
        content: str,
        doc_id: Optional[str] = None,
        doc_type: str = "auto",
        filename: str = "",
        extra_metadata: Optional[Dict[str, Any]] = None,
    ) -> Tuple[str, List[TextChunk]]:
        """入口：基于 LangChain 标准切分器将文本切分为编号后的分段列表"""
        if not doc_id:
            doc_id = self.compute_doc_id(content, filename)

        if doc_type == "auto":
            is_md = filename.endswith((".md", ".markdown")) or self._is_markdown(content)
            doc_type = "markdown" if is_md else "text"

        if doc_type == "markdown":
            raw_docs = self._chunk_markdown(content)
        else:
            raw_docs = self._chunk_plain_text(content)

        # 结构化编号与封装 TextChunk
        chunks: List[TextChunk] = []
        current_search_idx = 0

        for idx, doc in enumerate(raw_docs):
            chunk_id = f"{doc_id}#c{idx:04d}"
            text = doc.page_content.strip()
            if not text or len(text) < self.min_chunk_size:
                continue

            # 从 LangChain doc.metadata 中提取 H1~H6 标题层级路径
            title_path = [
                doc.metadata[k]
                for k in ["H1", "H2", "H3", "H4", "H5", "H6"]
                if k in doc.metadata and doc.metadata[k]
            ]

            # 精准计算在原始文本中的字符起止偏移量
            start_char, end_char = self._locate_offsets(content, text, current_search_idx)
            if start_char != -1:
                current_search_idx = start_char + 1
            else:
                start_char, end_char = 0, len(text)

            meta = dict(extra_metadata or {})
            meta["doc_type"] = doc_type
            if filename:
                meta["filename"] = filename
            # 合并 LangChain 提取的其他元数据
            for k, v in doc.metadata.items():
                if k not in ["H1", "H2", "H3", "H4", "H5", "H6"]:
                    meta[k] = v

            chunks.append(
                TextChunk(
                    chunk_id=chunk_id,
                    doc_id=doc_id,
                    chunk_index=idx,
                    content=text,
                    char_count=len(text),
                    start_char=start_char,
                    end_char=end_char,
                    title_path=title_path,
                    metadata=meta,
                )
            )

        return doc_id, chunks

    def _locate_offsets(self, content: str, chunk_text: str, start_search_from: int = 0) -> Tuple[int, int]:
        """在原始内容中定位切片的字符起止偏移"""
        # 1. 尝试直接完整匹配
        pos = content.find(chunk_text, start_search_from)
        if pos != -1:
            return pos, pos + len(chunk_text)

        # 2. 尝试通过首行和末行联合定位（消除换行/空白字符差异）
        lines = [l.strip() for l in chunk_text.splitlines() if l.strip()]
        if lines:
            first_line = lines[0]
            last_line = lines[-1]
            p1 = content.find(first_line, start_search_from)
            if p1 == -1:
                p1 = content.find(first_line)

            if p1 != -1:
                p2 = content.find(last_line, p1)
                if p2 != -1:
                    return p1, p2 + len(last_line)
                return p1, p1 + len(chunk_text)

        # 3. 兜底全局直接匹配
        pos = content.find(chunk_text)
        if pos != -1:
            return pos, pos + len(chunk_text)

        return -1, -1

    def _is_markdown(self, text: str) -> bool:
        """粗略判断是否包含常见 Markdown 语法"""
        patterns = [
            r"^#{1,6}\s+",        # 标题
            r"^```[\w]*\n",       # 代码块
            r"\[.*?\]\(.*?\)",    # 超链接
            r"^\s*[-*+]\s+",      # 无序列表
            r"^\s*\d+\.\s+",      # 有序列表
        ]
        return any(re.search(p, text, re.MULTILINE) for p in patterns)

    def _chunk_markdown(self, text: str):
        """采用 LangChain MarkdownHeaderTextSplitter + RecursiveCharacterTextSplitter 组合切分"""
        # 第一阶段：按 Markdown 标题进行大纲层级切分
        header_splits = self.markdown_splitter.split_text(text)
        # 第二阶段：超长章节通过递归切分器进行滑动窗口二级切分
        return self.text_splitter.split_documents(header_splits)

    def _chunk_plain_text(self, text: str):
        """采用 LangChain RecursiveCharacterTextSplitter 进行纯文本递归切分"""
        return self.text_splitter.create_documents([text])
