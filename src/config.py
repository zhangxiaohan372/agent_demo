import os
from pathlib import Path
from dataclasses import dataclass
from dotenv import load_dotenv
from sqlalchemy.engine import URL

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

    # 大模型相关配置（优先使用 Gemini，其次使用 OpenAI 兼容接口）
    gemini_api_key: str = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", "")
    gemini_model_name: str = os.getenv("GEMINI_MODEL_NAME", "gemini-4-hydrogen")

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
    def has_gemini_key(self) -> bool:
        """是否配置了有效的 Gemini API Key"""
        return bool(self.gemini_api_key and not self.gemini_api_key.startswith("your-"))

    @property
    def has_openai_key(self) -> bool:
        """是否配置了有效的 OpenAI API Key"""
        return bool(self.openai_api_key and not self.openai_api_key.startswith("your-"))

    @property
    def has_llm_key(self) -> bool:
        """是否配置了任意可用的大模型 API Key"""
        return self.has_gemini_key or self.has_openai_key

    @property
    def active_llm_provider(self) -> str:
        """当前生效的大模型提供方"""
        if self.has_gemini_key:
            return "gemini"
        if self.has_openai_key:
            return "openai"
        return "none"

    @property
    def active_model_name(self) -> str:
        """当前生效的模型名称"""
        if self.has_gemini_key:
            return self.gemini_model_name
        return self.openai_model_name

    @property
    def sqlalchemy_url(self) -> URL:
        """SQLAlchemy 连接串（MySQL + pymysql 驱动，自动转义用户名/密码中的特殊字符）"""
        return URL.create(
            drivername="mysql+pymysql",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
            query={"charset": "utf8mb4"},
        )


# 全局单例配置
settings = Settings()
