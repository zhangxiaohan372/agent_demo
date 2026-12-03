import threading

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from src.config import settings


class Base(DeclarativeBase):
    """所有 ORM 模型的基类"""
    pass


# 全局引擎（连接复用 demo_ceshi 库，与 Java 项目共享）
engine = create_engine(
    settings.sqlalchemy_url,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

_db_initialized = False
_init_lock = threading.Lock()


def get_session():
    """获取一个新的数据库会话"""
    return SessionLocal()


def _ensure_extended_columns():
    """幂等补齐缺失表及 agent_demo 在 demo_ceshi 表上的扩展列。

    demo_ceshi 的表通常由 Java 侧建好；若表尚未创建则先通过 ORM 补齐，
    再对已有表补齐缺失的扩展列：
    - t_material_paragraph.title_path  （Markdown 标题面包屑，JSON 数组）
    - t_knowledge_point.content        （知识点描述）
    - t_knowledge_point.keywords       （关键词，JSON 数组）
    """
    # 确保所有 ORM 模型已注册到 Base.metadata
    import src.db_models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    with engine.begin() as conn:
        cols = {c["name"] for c in inspector.get_columns("t_material_paragraph")}
        if "title_path" not in cols:
            conn.execute(text(
                "ALTER TABLE t_material_paragraph "
                "ADD COLUMN title_path TEXT NULL COMMENT '标题面包屑(JSON数组)'"
            ))

        cols = {c["name"] for c in inspector.get_columns("t_knowledge_point")}
        if "content" not in cols:
            conn.execute(text(
                "ALTER TABLE t_knowledge_point "
                "ADD COLUMN content TEXT NULL COMMENT '知识点描述'"
            ))
        if "keywords" not in cols:
            conn.execute(text(
                "ALTER TABLE t_knowledge_point "
                "ADD COLUMN keywords TEXT NULL COMMENT '关键词(JSON数组)'"
            ))


def init_db():
    """初始化数据库连接并幂等补齐扩展列（进程内仅执行一次）"""
    global _db_initialized
    if _db_initialized:
        return
    with _init_lock:
        if _db_initialized:
            return
        _ensure_extended_columns()
        _db_initialized = True
