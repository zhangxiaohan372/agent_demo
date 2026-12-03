"""
[向后兼容适配层]
LangGraph Agent 核心逻辑已重构并迁移至 `src/agent/` 模块：
- LLM 配置: `src.agent.llm`
- 状态定义: `src.agent.state`
- 工具定义: `src.agent.tools`
- 工作流图: `src.agent.graph`

直接运行本脚本将启动 Agent 交互演示。
"""

from src.agent import build_graph, build_llm_graph, build_mock_graph, get_llm, is_llm_ready, AgentState
from examples.demo_agent import run

__all__ = [
    "build_graph",
    "build_llm_graph",
    "build_mock_graph",
    "get_llm",
    "is_llm_ready",
    "AgentState",
]

if __name__ == "__main__":
    run()
