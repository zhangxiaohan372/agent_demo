from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

# 复用 main.py 中定义的图
from main import build_graph, AgentState

app = FastAPI(title="LangGraph Agent Service", version="1.0.0")

# 初始化已编译的 Graph
agent_app = build_graph()


class InvokeRequest(BaseModel):
    message: str


class InvokeResponse(BaseModel):
    messages: list[str]
    count: int


@app.get("/")
def root():
    return {"status": "ok", "message": "LangGraph Agent API is running"}


@app.post("/run", response_model=InvokeResponse)
def run_agent(req: InvokeRequest):
    """
    通过接口调用 LangGraph 工作流
    """
    initial_input: AgentState = {
        "messages": [req.message],
        "count": 0,
    }
    result = agent_app.invoke(initial_input)
    return {
        "messages": result["messages"],
        "count": result["count"],
    }


if __name__ == "__main__":
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
