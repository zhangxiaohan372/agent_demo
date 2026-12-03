# 智能知识库与 Agent 系统架构指南

本文档介绍本地智能体知识库系统的设计理念、模块拆分与工作流集成方案。

## 1. 核心设计原则
系统致力于在低资源消耗前提下，提供清晰、稳定、免向量模型（Zero-Embedding）依赖的知识库与智能体协作体验。
- **免向量依赖**：利用关系型数据库与全文索引，免去沉重的 Embedding 模型部署与冷启动耗时。
- **层级感知切分**：保留 Markdown 标题路径作为面包屑上下文，有效避免分块语义丢失。
- **全局唯一编号**：每个分片均生成 `doc_xxx#c0001` 格式的唯一 ID，便于引用与溯源。
- **LangGraph 无缝协同**：将知识库检索无缝包装为 LangGraph Tool，智能体按需自主触发。

## 2. 关键模块说明

### 2.1 文档切分器 (DocumentParser)
切分器具备针对 Markdown 的 AST/正则保护机制：
- 保护代码块中的注释符号不被误判为 Markdown 标题。
- 自动维护标题栈（H1 到 H6）。
- 超长内容使用滑动窗口与标点递归保护进行二次切分。

```python
# 示例：通过 DocumentParser 切分文档
parser = DocumentParser(max_chunk_size=300, chunk_overlap=30)
doc_id, chunks = parser.parse_and_chunk(content=markdown_text)
```

### 2.2 存储引擎 (KnowledgeStore)
采用本地嵌入式 SQLite 作为底层存储。
支持事务写入、外键级联删除以及 FTS5 全文检索。
数据存储于 `data/knowledge_base.db`，便于备份与版本跟踪。

### 2.3 智能体流转 (LangGraph Agent)
采用经典的 ReAct 工具调用循环：
1. 接收用户问题。
2. 模型判断是否需要调用 `search_knowledge_base` 或 `list_indexed_documents`。
3. 执行工具并获取真实分片内容。
4. 基于事实生成回答并给出清晰的溯源信息。
