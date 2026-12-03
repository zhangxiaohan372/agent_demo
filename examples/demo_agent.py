from langchain_core.messages import HumanMessage
from src.agents.qa_agent import build_graph, AgentState
from src.config import settings
from src.llm import is_llm_ready, extract_message_text


def run():
    print("=" * 65)
    print("🤖 运行 LangGraph Agent 交互演示")
    print("=" * 65)

    if not is_llm_ready():
        print("🟡 未检测到 GEMINI_API_KEY 或 OPENAI_API_KEY，无法运行真实大模型 Agent。")
        print("💡 请先在根目录 .env 中配置 GEMINI_API_KEY 或 OPENAI_API_KEY。")
        return

    print(
        f"🟢 已检测到 {settings.active_llm_provider.upper()} API Key"
        f"（模型: {settings.active_model_name}），将以真实大模型模式 (ReAct + 工具调用) 运行！"
    )

    app = build_graph()

    question = "请在知识库中帮我检索关于 Chunker 分块器和切分机制的说明。"
    print(f"\n[用户提问]: {question}\n")
    print("⏳ 正在流转 LangGraph 工作流...")

    initial_input: AgentState = {
        "messages": [HumanMessage(content=question)],
        "count": 0,
        "extra_info": {},
    }

    result = app.invoke(initial_input)

    print("\n" + "-" * 40 + " Agent 输出 " + "-" * 40)
    last_msg = result["messages"][-1]
    reply = extract_message_text(last_msg)
    print(reply)
    print("-" * 90)
    print(f"📊 流程总流转步数: {result.get('count', 0)}, 总消息记录数: {len(result['messages'])}")
    print("=" * 65)


if __name__ == "__main__":
    run()
