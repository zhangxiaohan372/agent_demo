from pathlib import Path
from src.knowledge import DocStore, process_and_store


def run():
    print("=" * 65)
    print("🚀 运行知识库演示：文档加载 -> 切分 -> MySQL 存库 -> 关键词检索")
    print("=" * 65)

    sample_file = Path(__file__).parent / "sample_data" / "system_architecture.md"
    if not sample_file.exists():
        print(f"❌ 示例文件未找到: {sample_file}")
        return

    print(f"\n[1] 正在处理示例文件: {sample_file.name} ...")
    material_id, paragraph_count = process_and_store(sample_file)
    print(f"✅ 处理完成！已生成资料 ID: {material_id}，切分段落数: {paragraph_count}")

    store = DocStore()
    docs = store.list_documents()
    print("\n[2] 当前数据库中已收录的资料:")
    for d in docs:
        print(f"  📄 [{d.id}] 资料名: {d.title:<28} | 文件: {d.file_name} | 段落数: {d.paragraph_count:>2} | 字数: {d.word_count:>4}")

    chunks = store.get_chunks_by_doc(material_id)
    print(f"\n[3] 抽样查看资料的前 2 个段落细节:")
    for c in chunks[:2]:
        title_str = " > ".join(c["title_path"]) if c["title_path"] else "根节点"
        print(f"  🔹 段落ID: {c['paragraph_id']} (序号 {c['paragraph_index']})")
        print(f"     章节路径: {title_str}")
        print(f"     字数: {c['word_count']}")
        preview = c["content"].splitlines()[0] if c["content"].splitlines() else ""
        print(f"     内容开头: {preview[:45]}...")

    keyword = "Chunker"
    print(f"\n[4] 测试关键词检索: '{keyword}'")
    matches = store.search_chunks(keyword=keyword, limit=2)
    for idx, m in enumerate(matches, 1):
        print(f"  📌 命中 [{idx}] 段落 {m['paragraph_id']} | 章节: {' > '.join(m['title_path'])}")
        print(f"     正文摘录:\n{m['content'].strip()[:120]}...\n")

    print("=" * 65)
    print("🎉 知识库演示跑通！文档已存入 MySQL demo_ceshi 库。")
    print("=" * 65)


if __name__ == "__main__":
    run()
