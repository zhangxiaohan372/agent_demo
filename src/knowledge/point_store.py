import json
from typing import List

from sqlalchemy import select

from src.db import SessionLocal, init_db
from src.db_models import KnowledgePoint as KnowledgePointORM
from src.knowledge.models import KnowledgePoint


class PointStore:
    """知识点库存储（MySQL demo_ceshi.t_knowledge_point，扩展 content/keywords）"""

    def __init__(self):
        init_db()

    def save_points(self, points: List[KnowledgePoint]) -> int:
        """批量写入知识点"""
        with SessionLocal.begin() as session:
            for p in points:
                orm = KnowledgePointORM(
                    material_id=p.material_id,
                    name=p.name,
                    content=p.content or None,
                    keywords=json.dumps(p.keywords, ensure_ascii=False) if p.keywords else None,
                )
                session.add(orm)
        return len(points)

    def list_points(self) -> List[KnowledgePoint]:
        """列出所有知识点"""
        with SessionLocal() as session:
            rows = session.execute(
                select(KnowledgePointORM).order_by(KnowledgePointORM.id.desc())
            ).scalars().all()
            return [self._to_dataclass(r) for r in rows]

    def search_points(self, keyword: str, limit: int = 10) -> List[KnowledgePoint]:
        """按关键词检索知识点"""
        with SessionLocal() as session:
            rows = session.execute(
                select(KnowledgePointORM)
                .where(
                    KnowledgePointORM.name.like(f"%{keyword}%")
                    | KnowledgePointORM.content.like(f"%{keyword}%")
                )
                .order_by(KnowledgePointORM.id.desc())
                .limit(limit)
            ).scalars().all()
            return [self._to_dataclass(r) for r in rows]

    @staticmethod
    def _to_dataclass(r: KnowledgePointORM) -> KnowledgePoint:
        return KnowledgePoint(
            id=r.id,
            material_id=r.material_id,
            name=r.name,
            content=r.content or "",
            keywords=json.loads(r.keywords) if r.keywords else [],
            created_at=str(r.create_time) if r.create_time else None,
        )
