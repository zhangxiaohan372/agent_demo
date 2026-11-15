import operator
from typing import Annotated, TypedDict
from langgraph.graph import END, START, StateGraph


# 1. 定义图的状态 (State)
# Annotated[list[str], operator.add] 表示 messages 字段在各节点返回时执行追加操作，而不是覆盖
class AgentState(TypedDict):
    messages: Annotated[list[str], operator.add]
    count: int


# 2. 定义各个节点 (Nodes)
def node_greet(state: AgentState) -> dict:
    print(f"[Node 1: greet] 接收到消息数: {len(state['messages'])}, count: {state.get('count', 0)}")
    return {
        "messages": ["系统已就绪，正在准备处理数据..."],
        "count": state.get("count", 0) + 1,
    }


def node_process(state: AgentState) -> dict:
    print(f"[Node 2: process] 接收到消息数: {len(state['messages'])}, count: {state.get('count', 0)}")
    return {
        "messages": ["数据处理完成，工作流执行成功！"],
        "count": state.get("count", 0) + 1,
    }


# 3. 构建状态图 (Graph)
def build_graph():
    builder = StateGraph(AgentState)

    # 添加节点
    builder.add_node("greet", node_greet)
    builder.add_node("process", node_process)

    # 定义执行边 (Edge)
    builder.add_edge(START, "greet")
    builder.add_edge("greet", "process")
    builder.add_edge("process", END)

    # 编译成可执行应用
    return builder.compile()


def main():
    app = build_graph()

    # 打印 ASCII 结构图
    try:
        print("=== 工作流拓扑图 ===")
        print(app.get_graph().draw_ascii())
    except Exception:
        pass

    # 执行图
    print("\n=== 开始执行工作流 ===")
    initial_input: AgentState = {
        "messages": ["用户输入：启动任务流程"],
        "count": 0,
    }

    result = app.invoke(initial_input)

    print("\n=== 执行最终输出 ===")
    print("累计消息队列:")
    for idx, msg in enumerate(result["messages"], start=1):
        print(f"  {idx}. {msg}")
    print(f"最终计数值: {result['count']}")


if __name__ == "__main__":
    main()
