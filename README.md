# Agent Demo (LangGraph + FastAPI)

本项目基于 **Python 3.13** 与 **[uv](https://docs.astral.sh/uv/)** 进行依赖与环境管理，集成了 **[LangGraph](https://langchain-ai.github.io/langgraph/)** 与 **[FastAPI](https://fastapi.tiangolo.com/)**。

---

## 快速上手

### 1. 命令行运行 LangGraph 基础流程
```powershell
uv run python main.py
```

### 2. 启动 FastAPI Web 接口服务
```powershell
uv run python server.py
# 或者使用 uvicorn 命令
uv run uvicorn server:app --reload --port 8000
```
启动后访问接口文档：
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- 测试接口：`POST http://127.0.0.1:8000/run`，请求体形如 `{"message": "测试任务"}`

### 3. 项目核心文件说明
- [main.py](file:///d:/studySpace/agent_demo/main.py): LangGraph 状态图工作流逻辑。
- [server.py](file:///d:/studySpace/agent_demo/server.py): FastAPI 服务，封装并暴露 LangGraph 图为 HTTP 接口。
- [pyproject.toml](file:///d:/studySpace/agent_demo/pyproject.toml): 项目依赖配置。
- [.env.example](file:///d:/studySpace/agent_demo/.env.example): 环境变量模版。
