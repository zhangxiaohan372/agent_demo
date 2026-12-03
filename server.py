import uvicorn
from src.config import settings
from src.api import create_app

# FastAPI 应用实例
app = create_app()

if __name__ == "__main__":
    print(f"🚀 正在启动 Agent & Knowledge API 服务: http://{settings.server_host}:{settings.server_port}")
    print(f"📖 Swagger 交互式接口文档: http://{settings.server_host}:{settings.server_port}/docs")
    uvicorn.run("server:app", host=settings.server_host, port=settings.server_port, reload=True)
