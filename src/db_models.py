from sqlalchemy import BigInteger, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from src.db import Base


class Material(Base):
    """学习资料表（对齐 demo_ceshi.t_material）"""
    __tablename__ = "t_material"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, default=1)
    course_id: Mapped[int] = mapped_column(BigInteger, nullable=False, default=1)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=True)
    word_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="READY")
    content: Mapped[str] = mapped_column(Text, nullable=True)
    file_url: Mapped[str] = mapped_column(String(500), nullable=True)
    create_time: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
    update_time: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())


class MaterialParagraph(Base):
    """资料段落表（对齐 demo_ceshi.t_material_paragraph，扩展 title_path）"""
    __tablename__ = "t_material_paragraph"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    material_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    paragraph_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    title_path: Mapped[str] = mapped_column(Text, nullable=True)  # 扩展列：JSON 数组
    create_time: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())


class KnowledgePoint(Base):
    """资料知识点表（对齐 demo_ceshi.t_knowledge_point，扩展 content/keywords）"""
    __tablename__ = "t_knowledge_point"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    material_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=True)      # 扩展列：知识点描述
    keywords: Mapped[str] = mapped_column(Text, nullable=True)     # 扩展列：JSON 数组
    create_time: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
