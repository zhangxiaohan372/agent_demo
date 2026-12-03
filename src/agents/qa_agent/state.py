from typing import Annotated, TypedDict, Any

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """知识库问答 Agent 的 LangGraph 状态定义
    - messages: 具备自动增量累加特性的消息队列
    - count: 节点流转步数计数器
    - extra_info: 运行时可选的上下文信息
    """
    messages: Annotated[list[BaseMessage], add_messages]
    count: int
    extra_info: dict[str, Any]
