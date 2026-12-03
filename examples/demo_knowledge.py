from pathlib import Path
from src.knowledge import DocumentParser, KnowledgeStore, process_and_store

def run():
    print("=" * 65)
    print("🚀 运行知识库演示：文档切分 -> 规范编号 -> SQLite 存库 -> 关键词检索")
    print("=" * 65)

    sample_file = Path(__file__).parent / "sample_data" / "system_architecture.md"
    if not sample_file.exists():
        print(f"❌ 示例文件未找到: {sample_file}")
        return

    # 1. 采用便捷函数处理并入库
    print(f"\n[1] 正在处理示例文件: {sample_file.name} ...")
    doc_id, chunk_count = process_and_store(sample_file)
    print(f"✅ 处理完成！已生成文档 ID: {doc_id}，切分分块数: {chunk_count}")

    # 2. 查询文档库列表
    store = KnowledgeStore()
    docs = store.list_documents()
    print("\n[2] 当前数据库中已收录的文档:")
    for d in docs:
        print(f"  📄 [{d.doc_id}] 文件: {d.filename:<25} | 分片数: {d.total_chunks:>2} | 字符数: {d.char_count:>4}")

    # 3. 打印部分分段详情
    chunks = store.get_chunks_by_doc(doc_id)
    print(f"\n[3] 抽样查看文档的前 2 个分片细节:")
    for c in chunks[:2]:
        title_str = " > ".join(c["title_path"]) if c["title_path"] else "根节点"
        print(f"  🔹 分片编号: {c['chunk_id']}")
        print(f"     章节路径: {title_str}")
        print(f"     字符范围: [{c['start_char']} -> {c['end_char']}] (共 {c['char_count']} 字)")
        preview = c['content'].splitlines()[0] if c['content'].splitlines() else ""
        print(f"     内容开头: {preview[:45]}...")

    # 4. 执行关键词检索测试
    keyword = "DocumentParser"
    print(f"\n[4] 测试关键词检索: '{keyword}'")
    matches = store.search_chunks(keyword=keyword, limit=2)
    for idx, m in enumerate(matches, 1):
        print(f"  📌 命中 [{idx}] {m['chunk_id']} | 章节: {' > '.join(m['title_path'])}")
        print(f"     正文摘录:\n{m['content'].strip()[:120]}...\n")

    print("=" * 65)
    print("🎉 知识库演示跑通！无需 Embedding 向量模型，极速完成结构化检索。")
    print("=" * 65)


if __name__ == "__main__":
    run()
