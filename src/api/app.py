from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router


def create_app() -> FastAPI:
    """FastAPI 应用工厂函数"""
    app = FastAPI(
        title="Agent Demo - LangGraph & Knowledge API",
        description="集成了 LangGraph 智能体流程引擎、Markdown/纯文本智能切分、结构化编号与 SQLite 存储的统一服务平台。",
        version="2.0.0",
    )

    # 跨域支持
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # 注册路由
    app.include_router(router)

    return app
