import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Union

from src.config import settings
from src.knowledge.models import KnowledgePoint, Question


class PointStore:
    """知识点库存储管理器（knowledge_points.db）：存放提炼出的知识点与题库。

    与原始文档库（DocStore / raw_docs.db）物理分离。
    """

    def __init__(self, db_path: Optional[Union[str, Path]] = None):
        self.db_path = Path(db_path) if db_path else settings.knowledge_points_db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self):
        """初始化知识点表与题库表"""
        with self._get_connection() as conn:
            conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_points (
                point_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                keywords TEXT,
                source_doc_id TEXT,
                source_chunk_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """)

            conn.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                question_id TEXT PRIMARY KEY,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                point_ids TEXT,
                source_doc_id TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """)

            conn.execute("CREATE INDEX IF NOT EXISTS idx_points_doc ON knowledge_points(source_doc_id);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_points_chunk ON knowledge_points(source_chunk_id);")
            conn.commit()

    # ------------------------------------------------------------------
    # 知识点
    # ------------------------------------------------------------------

    def save_points(self, points: List[KnowledgePoint]) -> int:
        """批量写入知识点（已存在则覆盖）"""
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            records = [
                (
                    p.point_id,
                    p.title,
                    p.content,
                    json.dumps(p.keywords, ensure_ascii=False),
                    p.source_doc_id,
                    p.source_chunk_id,
                    now_str,
                )
                for p in points
            ]
            cursor.executemany("""
            INSERT INTO knowledge_points (point_id, title, content, keywords, source_doc_id, source_chunk_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(point_id) DO UPDATE SET
                title = excluded.title,
                content = excluded.content,
                keywords = excluded.keywords,
                source_doc_id = excluded.source_doc_id,
                source_chunk_id = excluded.source_chunk_id;
            """, records)
            conn.commit()
        return len(points)

    def list_points(self) -> List[KnowledgePoint]:
        """列出所有知识点"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM knowledge_points ORDER BY created_at DESC;")
            rows = cursor.fetchall()
        return [
            KnowledgePoint(
                point_id=r["point_id"],
                title=r["title"],
                content=r["content"],
                keywords=json.loads(r["keywords"]) if r["keywords"] else [],
                source_doc_id=r["source_doc_id"] or "",
                source_chunk_id=r["source_chunk_id"] or "",
                created_at=r["created_at"],
            )
            for r in rows
        ]

    def search_points(self, keyword: str, limit: int = 10) -> List[KnowledgePoint]:
        """按关键词检索知识点"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT * FROM knowledge_points
            WHERE title LIKE ? OR content LIKE ? OR keywords LIKE ?
            ORDER BY created_at DESC
            LIMIT ?;
            """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", limit))
            rows = cursor.fetchall()
        return [
            KnowledgePoint(
                point_id=r["point_id"],
                title=r["title"],
                content=r["content"],
                keywords=json.loads(r["keywords"]) if r["keywords"] else [],
                source_doc_id=r["source_doc_id"] or "",
                source_chunk_id=r["source_chunk_id"] or "",
                created_at=r["created_at"],
            )
            for r in rows
        ]

    # ------------------------------------------------------------------
    # 题库
    # ------------------------------------------------------------------

    def save_questions(self, questions: List[Question]) -> int:
        """批量写入题目（已存在则覆盖）"""
        now_str = datetime.now().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            records = [
                (
                    q.question_id,
                    q.question,
                    q.answer,
                    json.dumps(q.point_ids, ensure_ascii=False),
                    q.source_doc_id,
                    now_str,
                )
                for q in questions
            ]
            cursor.executemany("""
            INSERT INTO questions (question_id, question, answer, point_ids, source_doc_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(question_id) DO UPDATE SET
                question = excluded.question,
                answer = excluded.answer,
                point_ids = excluded.point_ids,
                source_doc_id = excluded.source_doc_id;
            """, records)
            conn.commit()
        return len(questions)

    def list_questions(self) -> List[Question]:
        """列出所有题目"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM questions ORDER BY created_at DESC;")
            rows = cursor.fetchall()
        return [
            Question(
                question_id=r["question_id"],
                question=r["question"],
                answer=r["answer"],
                point_ids=json.loads(r["point_ids"]) if r["point_ids"] else [],
                source_doc_id=r["source_doc_id"] or "",
                created_at=r["created_at"],
            )
            for r in rows
        ]
