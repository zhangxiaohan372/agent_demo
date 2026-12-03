import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any, Union

from src.config import settings
from src.knowledge.models import TextChunk, Document


class KnowledgeStore:
    """SQLite 结构化知识库存储管理器（免向量化，支持关系与全文检索）"""

    def __init__(self, db_path: Optional[Union[str, Path]] = None):
        if db_path is None:
            self.db_path = settings.default_db_path
        else:
            self.db_path = Path(db_path)

        # 确保数据库所在目录存在
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self):
        """初始化表结构与全文索引"""
        with self._get_connection() as conn:
            # 1. 文档主表
            conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                doc_id TEXT PRIMARY KEY,
                filename TEXT,
                doc_type TEXT,
                char_count INTEGER,
                total_chunks INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """)

            # 2. 分段数据表
            conn.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                doc_id TEXT NOT NULL,
                chunk_index INTEGER NOT NULL,
                title_path TEXT,
                content TEXT NOT NULL,
                char_count INTEGER NOT NULL,
                start_char INTEGER,
                end_char INTEGER,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(doc_id) REFERENCES documents(doc_id) ON DELETE CASCADE
            );
            """)

            # 3. 索引
            conn.execute("CREATE INDEX IF NOT EXISTS idx_chunks_doc_id ON chunks(doc_id);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_chunks_index ON chunks(doc_id, chunk_index);")

            # 4. 可选：SQLite FTS5 全文搜索虚表
            try:
                conn.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
                    chunk_id UNINDEXED,
                    doc_id UNINDEXED,
                    content,
                    title_path
                );
                """)
            except sqlite3.OperationalError:
                pass

            conn.commit()

    def save_document(
        self,
        doc_id: str,
        chunks: List[TextChunk],
        filename: str = "",
        doc_type: str = "text"
    ) -> int:
        """保存文档及其所有分段到 SQLite（事务写入，已存在则覆盖）"""
        total_chars = sum(c.char_count for c in chunks)
        now_str = datetime.now().isoformat()

        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 1. 写入/更新文档元数据
            cursor.execute("""
            INSERT INTO documents (doc_id, filename, doc_type, char_count, total_chunks, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(doc_id) DO UPDATE SET
                filename = excluded.filename,
                doc_type = excluded.doc_type,
                char_count = excluded.char_count,
                total_chunks = excluded.total_chunks,
                updated_at = excluded.updated_at;
            """, (doc_id, filename, doc_type, total_chars, len(chunks), now_str, now_str))

            # 2. 清理旧 chunks
            cursor.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
            try:
                cursor.execute("DELETE FROM chunks_fts WHERE doc_id = ?", (doc_id,))
            except sqlite3.OperationalError:
                pass

            # 3. 批量插入新分段
            chunk_records = [
                (
                    c.chunk_id,
                    c.doc_id,
                    c.chunk_index,
                    json.dumps(c.title_path, ensure_ascii=False),
                    c.content,
                    c.char_count,
                    c.start_char,
                    c.end_char,
                    json.dumps(c.metadata, ensure_ascii=False),
                    now_str
                )
                for c in chunks
            ]

            cursor.executemany("""
            INSERT INTO chunks (chunk_id, doc_id, chunk_index, title_path, content, char_count, start_char, end_char, metadata, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """, chunk_records)

            # 4. 同步至 FTS5 全文索引
            try:
                fts_records = [
                    (
                        c.chunk_id,
                        c.doc_id,
                        c.content,
                        " > ".join(c.title_path)
                    )
                    for c in chunks
                ]
                cursor.executemany("""
                INSERT INTO chunks_fts (chunk_id, doc_id, content, title_path)
                VALUES (?, ?, ?, ?);
                """, fts_records)
            except sqlite3.OperationalError:
                pass

            conn.commit()

        return len(chunks)

    def get_chunks_by_doc(self, doc_id: str) -> List[Dict[str, Any]]:
        """按文档 ID 获取所有分段（按 chunk_index 排序）"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT chunk_id, doc_id, chunk_index, title_path, content, char_count, start_char, end_char, metadata, created_at
            FROM chunks
            WHERE doc_id = ?
            ORDER BY chunk_index ASC;
            """, (doc_id,))
            rows = cursor.fetchall()

        result = []
        for r in rows:
            d = dict(r)
            d["title_path"] = json.loads(d["title_path"]) if d["title_path"] else []
            d["metadata"] = json.loads(d["metadata"]) if d["metadata"] else {}
            result.append(d)
        return result

    def get_chunk(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """按唯一 chunk_id 获取单个分段"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM chunks WHERE chunk_id = ?", (chunk_id,))
            row = cursor.fetchone()
            if not row:
                return None
            d = dict(row)
            d["title_path"] = json.loads(d["title_path"]) if d["title_path"] else []
            d["metadata"] = json.loads(d["metadata"]) if d["metadata"] else {}
            return d

    def search_chunks(self, keyword: str, limit: int = 5) -> List[Dict[str, Any]]:
        """基于关键词的结构化匹配检索（支持标题、正文及文档信息关联）"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT c.*, d.filename 
            FROM chunks c
            LEFT JOIN documents d ON c.doc_id = d.doc_id
            WHERE c.content LIKE ? OR c.title_path LIKE ?
            ORDER BY c.doc_id, c.chunk_index
            LIMIT ?;
            """, (f"%{keyword}%", f"%{keyword}%", limit))
            rows = cursor.fetchall()

        results = []
        for r in rows:
            d = dict(r)
            d["title_path"] = json.loads(d["title_path"]) if d["title_path"] else []
            d["metadata"] = json.loads(d["metadata"]) if d["metadata"] else {}
            results.append(d)
        return results

    def list_documents(self) -> List[Document]:
        """获取所有已录入文档列表"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents ORDER BY created_at DESC;")
            rows = cursor.fetchall()
            return [
                Document(
                    doc_id=r["doc_id"],
                    filename=r["filename"] or "",
                    doc_type=r["doc_type"] or "text",
                    char_count=r["char_count"] or 0,
                    total_chunks=r["total_chunks"] or 0,
                    created_at=r["created_at"],
                    updated_at=r["updated_at"],
                )
                for r in rows
            ]

    def delete_document(self, doc_id: str) -> bool:
        """删除文档及其级联的所有分片"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM documents WHERE doc_id = ?", (doc_id,))
            cursor.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
            try:
                cursor.execute("DELETE FROM chunks_fts WHERE doc_id = ?", (doc_id,))
            except sqlite3.OperationalError:
                pass
            conn.commit()
            return cursor.rowcount > 0
