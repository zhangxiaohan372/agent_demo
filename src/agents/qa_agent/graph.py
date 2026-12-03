from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from src.llm import get_llm
from src.agents.qa_agent.state import AgentState
from src.agents.qa_agent.tools import ALL_TOOLS


SYSTEM_PROMPT = """你是一个智能知识库助手与 Agent 专家。
你的任务是协助用户解答问题、分析技术架构，并在需要时检索本地知识库中的文档。
当用户询问知识库、系统设计、切分逻辑或具体业务文档时，请优先使用 search_knowledge_base 工具检索准确依据后再作答。
"""


def _call_model(state: AgentState) -> dict:
    llm = get_llm().bind_tools(ALL_TOOLS)
    messages = state["messages"]

    # 如果首条不是系统提示词，注入系统提示词
    if not messages or not isinstance(messages[0], SystemMessage):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

    response = llm.invoke(messages)
    return {
        "messages": [response],
        "count": state.get("count", 0) + 1,
    }


def build_graph():
    """构建连接大模型的标准 LangGraph 工作流（带知识库工具自动调用）"""
    workflow = StateGraph(AgentState)

    workflow.add_node("agent", _call_model)
    workflow.add_node("tools", ToolNode(ALL_TOOLS))

    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", tools_condition)
    workflow.add_edge("tools", "agent")

    return workflow.compile()
