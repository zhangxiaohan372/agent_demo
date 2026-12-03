import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv

# 加载 .env 环境变量
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class Settings:
    # 基础目录
    base_dir: Path = BASE_DIR
    data_dir: Path = DATA_DIR

    # MySQL 数据库配置（复用 demo_ceshi 库，与 Java 项目共享）
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", "3306"))
    db_user: str = os.getenv("DB_USER", "root")
    db_password: str = os.getenv("DB_PASSWORD", "123456")
    db_name: str = os.getenv("DB_NAME", "demo_ceshi")

    # 大模型相关配置
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "")
    openai_model_name: str = os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")

    # 文档切分参数
    default_max_chunk_size: int = int(os.getenv("MAX_CHUNK_SIZE", "500"))
    default_chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "50"))
    default_min_chunk_size: int = int(os.getenv("MIN_CHUNK_SIZE", "30"))

    # 服务端口配置
    server_host: str = os.getenv("SERVER_HOST", "127.0.0.1")
    server_port: int = int(os.getenv("SERVER_PORT", "8000"))

    @property
    def has_openai_key(self) -> bool:
        """是否配置了有效的 OpenAI API Key"""
        return bool(self.openai_api_key and not self.openai_api_key.startswith("your-"))

    @property
    def sqlalchemy_url(self) -> str:
        """SQLAlchemy 连接串（MySQL + pymysql 驱动）"""
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )


# 全局单例配置
settings = Settings()
