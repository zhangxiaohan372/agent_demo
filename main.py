import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import argparse
from src.agent import build_graph, AgentState, is_llm_ready
from src.knowledge import DocumentParser, KnowledgeStore, process_and_store

__all__ = ["build_graph", "AgentState"]


def run_full_check():
    """默认执行完整联动自检演示"""
    print("\n" + "=" * 65)
    print("🌟 Agent Demo 完整自检与联动演示")
    print("=" * 65)

    # 1. 运行文档预处理演示
    from examples.demo_knowledge import run as run_knowledge_demo
    print("\n>>> [环节 1/2] 测试文档切分与知识库入库...")
    run_knowledge_demo()

    # 2. 运行 Agent 问答演示
    from examples.demo_agent import run as run_agent_demo
    print("\n>>> [环节 2/2] 测试 LangGraph 智能体与工具调用...")
    run_agent_demo()

    print("\n" + "=" * 65)
    print("💡 更多操作命令:")
    print("  - 启动 Web API 服务:  uv run python main.py --server")
    print("  - 单独运行知识库演示:  uv run python main.py --knowledge")
    print("  - 单独运行 Agent 演示: uv run python main.py --agent")
    print("=" * 65 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Agent Demo 统一控制台入口",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--server",
        action="store_true",
        help="启动 FastAPI Web 接口服务",
    )
    parser.add_argument(
        "--agent",
        action="store_true",
        help="仅运行 LangGraph 智能体交互演示",
    )
    parser.add_argument(
        "--knowledge",
        action="store_true",
        help="仅运行文档切分与知识库持久化演示",
    )

    args = parser.parse_args()

    if args.server:
        import uvicorn
        from src.config import settings
        from server import app
        print(f"🚀 正在启动服务: http://{settings.server_host}:{settings.server_port}")
        uvicorn.run(app, host=settings.server_host, port=settings.server_port)
    elif args.agent:
        from examples.demo_agent import run
        run()
    elif args.knowledge:
        from examples.demo_knowledge import run
        run()
    else:
        run_full_check()


if __name__ == "__main__":
    main()
