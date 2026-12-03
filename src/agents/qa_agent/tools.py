from langchain_core.tools import tool

from src.knowledge.doc_store import DocStore


@tool
def search_knowledge_base(query: str) -> str:
    """在本地知识库中基于关键词检索相关的段落内容。
    当你需要回答与上传的文档、技术指南、架构设计或知识库相关的问题时，使用此工具。

    Args:
        query: 检索关键词或短语
    """
    store = DocStore()
    results = store.search_chunks(keyword=query, limit=4)

    if not results:
        return f"知识库中未检索到与 '{query}' 相关的段落内容。"

    output_lines = [f"=== 知识库检索结果（关键词：{query}，共 {len(results)} 条）==="]
    for idx, item in enumerate(results, start=1):
        paragraph_id = item.get("paragraph_id", "未知编号")
        file_name = item.get("file_name") or f"资料 {item.get('material_id', '未知')}"
        title_path = " > ".join(item.get("title_path") or []) or "根目录"
        content = item.get("content", "").strip()

        output_lines.append(f"\n[{idx}] 来源: {file_name} | 章节: {title_path} (段落ID: {paragraph_id})")
        output_lines.append(f"内容:\n{content}")

    return "\n".join(output_lines)


@tool
def list_indexed_documents() -> str:
    """列出当前知识库中已录入的所有资料列表及其统计信息。"""
    store = DocStore()
    docs = store.list_documents()

    if not docs:
        return "当前知识库中暂未录入任何资料。"

    lines = [f"=== 知识库已收录资料列表（共 {len(docs)} 篇）==="]
    for d in docs:
        lines.append(
            f"- [{d.id}] 资料名: {d.title} | 文件: {d.file_name} | 状态: {d.status} | 段落数: {d.paragraph_count} | 总字数: {d.word_count}"
        )
    return "\n".join(lines)


# 统一导出可用工具列表
ALL_TOOLS = [search_knowledge_base, list_indexed_documents]
