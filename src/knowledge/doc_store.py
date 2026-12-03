import json
from typing import List, Dict

from sqlalchemy import delete, func, select

from src.db import SessionLocal, init_db
from src.db_models import Material, MaterialParagraph
from src.knowledge.models import TextChunk, Document


class DocStore:
    """原始文档库存储（MySQL demo_ceshi.t_material + t_material_paragraph）"""

    def __init__(self):
        init_db()

    def save_document(
        self,
        title: str,
        file_name: str,
        content: str,
        chunks: List[TextChunk],
        user_id: int = 1,
        course_id: int = 1,
        status: str = "READY",
    ) -> int:
        """写入资料及其段落，返回 material_id（自增 ID）"""
        word_count = sum(c.word_count for c in chunks)

        with SessionLocal.begin() as session:
            material = Material(
                user_id=user_id,
                course_id=course_id,
                title=title,
                file_name=file_name,
                word_count=word_count,
                status=status,
                content=content,
            )
            session.add(material)
            session.flush()  # 先拿到自增 material.id
            material_id = material.id

            for c in chunks:
                session.add(
                    MaterialParagraph(
                        material_id=material_id,
                        paragraph_index=c.chunk_index,
                        content=c.content,
                        word_count=c.word_count,
                        title_path=json.dumps(c.title_path, ensure_ascii=False) if c.title_path else None,
                    )
                )

        return material_id

    def list_documents(self) -> List[Document]:
        """列出所有资料"""
        with SessionLocal() as session:
            materials = session.execute(
                select(Material).order_by(Material.id.desc())
            ).scalars().all()

            result = []
            for m in materials:
                para_count = session.execute(
                    select(func.count(MaterialParagraph.id)).where(MaterialParagraph.material_id == m.id)
                ).scalar() or 0
                result.append(
                    Document(
                        id=m.id,
                        title=m.title or "",
                        file_name=m.file_name or "",
                        word_count=m.word_count or 0,
                        status=m.status or "READY",
                        paragraph_count=para_count,
                        created_at=str(m.create_time) if m.create_time else None,
                    )
                )
            return result

    def get_chunks_by_doc(self, material_id: int) -> List[Dict]:
        """按资料 ID 获取所有段落"""
        with SessionLocal() as session:
            paras = session.execute(
                select(MaterialParagraph)
                .where(MaterialParagraph.material_id == material_id)
                .order_by(MaterialParagraph.paragraph_index.asc())
            ).scalars().all()
            return [self._para_to_dict(p) for p in paras]

    def search_chunks(self, keyword: str, limit: int = 5) -> List[Dict]:
        """按关键词检索段落（关联资料名与文件名）"""
        with SessionLocal() as session:
            rows = session.execute(
                select(MaterialParagraph, Material.file_name, Material.title)
                .join(Material, MaterialParagraph.material_id == Material.id)
                .where(MaterialParagraph.content.like(f"%{keyword}%"))
                .order_by(MaterialParagraph.material_id, MaterialParagraph.paragraph_index)
                .limit(limit)
            ).all()

            result = []
            for para, file_name, title in rows:
                d = self._para_to_dict(para)
                d["file_name"] = file_name
                d["title"] = title
                result.append(d)
            return result

    def delete_document(self, material_id: int) -> bool:
        """删除资料及其所有段落"""
        with SessionLocal.begin() as session:
            session.execute(delete(MaterialParagraph).where(MaterialParagraph.material_id == material_id))
            res = session.execute(delete(Material).where(Material.id == material_id))
            return (res.rowcount or 0) > 0

    @staticmethod
    def _para_to_dict(p: MaterialParagraph) -> Dict:
        return {
            "paragraph_id": p.id,
            "material_id": p.material_id,
            "paragraph_index": p.paragraph_index,
            "content": p.content,
            "word_count": p.word_count,
            "title_path": json.loads(p.title_path) if p.title_path else [],
        }
