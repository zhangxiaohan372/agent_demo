from typing import Literal
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from src.agent.llm import get_llm, is_llm_ready
from src.agent.state import AgentState
from src.agent.tools import ALL_TOOLS, search_knowledge_base


SYSTEM_PROMPT = """你是一个智能知识库助手与 Agent 专家。
你的任务是协助用户解答问题、分析技术架构，并在需要时检索本地知识库中的文档。
当用户询问知识库、系统设计、切分逻辑或具体业务文档时，请优先使用 search_knowledge_base 工具检索准确依据后再作答。
"""


# =========================================================================
# 1. 真实 LLM 工作流构建 (基于 LangGraph ReAct 模式)
# =========================================================================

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


def build_llm_graph():
    """构建连接大模型的标准 LangGraph 工作流（带知识库工具自动调用）"""
    workflow = StateGraph(AgentState)

    workflow.add_node("agent", _call_model)
    workflow.add_node("tools", ToolNode(ALL_TOOLS))

    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges("agent", tools_condition)
    workflow.add_edge("tools", "agent")

    return workflow.compile()


# =========================================================================
# 2. 离线 Mock 工作流构建 (无需 API Key 即可完整体验图流转与工具调用)
# =========================================================================

def _mock_node_understand(state: AgentState) -> dict:
    """Mock 意图理解节点"""
    last_msg = state["messages"][-1]
    query = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

    # 简单提取前几个词作为检索词，或若含有知识库相关关键词则触发知识库检索
    keywords = ["SQLite", "切分", "分段", "编号", "架构", "知识库", "Markdown"]
    matched_keyword = next((kw for kw in keywords if kw.lower() in query.lower()), "")

    knowledge_result = ""
    if matched_keyword:
        knowledge_result = search_knowledge_base.invoke({"query": matched_keyword})

    return {
        "extra_info": {
            "query": query,
            "matched_keyword": matched_keyword,
            "knowledge_result": knowledge_result,
        },
        "count": state.get("count", 0) + 1,
    }


def _mock_node_respond(state: AgentState) -> dict:
    """Mock 回复生成节点"""
    info = state.get("extra_info", {})
    query = info.get("query", "")
    keyword = info.get("matched_keyword", "")
    knowledge_result = info.get("knowledge_result", "")

    if knowledge_result:
        reply_content = (
            f"【Mock Agent 模式（未配置 LLM Key 或显式指定 Mock）】\n"
            f"我已识别到您查询中的关键概念：'{keyword}'，并为您成功调用了本地知识库检索工具：\n\n"
            f"{knowledge_result}\n\n"
            f"💡 提示：在根目录配置 `.env` 中的 `OPENAI_API_KEY` 即可无缝切换为真实大模型全自动推理！"
        )
    else:
        reply_content = (
            f"【Mock Agent 模式】收到您的消息: \"{query}\"\n"
            f"工作流节点流转成功！当前已执行至第 {state.get('count', 0) + 1} 步。\n"
            f"您可以尝试提问包含 'SQLite'、'切分'、'架构' 等词汇以体验本地知识库工具检索链路。"
        )

    return {
        "messages": [AIMessage(content=reply_content)],
        "count": state.get("count", 0) + 1,
    }


def build_mock_graph():
    """构建无需 API Key 的离线演示工作流"""
    workflow = StateGraph(AgentState)

    workflow.add_node("understand", _mock_node_understand)
    workflow.add_node("respond", _mock_node_respond)

    workflow.add_edge(START, "understand")
    workflow.add_edge("understand", "respond")
    workflow.add_edge("respond", END)

    return workflow.compile()


# =========================================================================
# 3. 统一入口
# =========================================================================

def build_graph(mock: bool = False):
    """根据配置或入参自动选择构建真实 LLM 图还是离线 Mock 图"""
    if not mock and is_llm_ready():
        return build_llm_graph()
    return build_mock_graph()
