from typing import List
from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage

from src.config import settings
from src.agents.qa_agent import build_graph, AgentState
from src.llm import is_llm_ready
from src.knowledge import Chunker, DocStore
from src.api.schemas import (
    ChatRequest,
    ChatResponse,
    DocumentUploadRequest,
    DocumentUploadResponse,
    DocumentItemResponse,
    SearchRequest,
    SearchResponse,
    ChunkItemResponse,
)

router = APIRouter()


@router.get("/health", tags=["System"])
def health_check():
    """系统健康检查与环境状态探测"""
    store = DocStore()
    docs = store.list_documents()
    return {
        "status": "healthy",
        "llm_ready": is_llm_ready(),
        "model_name": settings.openai_model_name,
        "raw_docs_db_path": str(settings.raw_docs_db_path),
        "knowledge_points_db_path": str(settings.knowledge_points_db_path),
        "indexed_documents_count": len(docs),
    }


# =========================================================================
# Agent 对话接口
# =========================================================================

@router.post("/agent/chat", response_model=ChatResponse, tags=["Agent"])
def chat_with_agent(req: ChatRequest):
    """与 LangGraph 智能体对话（自动集成知识库检索工具）"""
    app = build_graph()

    initial_input: AgentState = {
        "messages": [HumanMessage(content=req.message)],
        "count": 0,
        "extra_info": {},
    }

    try:
        result = app.invoke(initial_input)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent 执行失败: {str(e)}")

    last_msg = result["messages"][-1]
    reply_text = last_msg.content if hasattr(last_msg, "content") else str(last_msg)

    return ChatResponse(
        reply=reply_text,
        step_count=result.get("count", 0),
        history_length=len(result["messages"]),
    )


# 兼容原老版本 server.py 的 /run 接口
@router.post("/run", tags=["Compatibility"])
def legacy_run(req: dict):
    """向后兼容原 demo 的 /run 接口"""
    user_msg = req.get("message", "启动任务流程")
    app = build_graph()
    initial_input: AgentState = {
        "messages": [HumanMessage(content=user_msg)],
        "count": 0,
        "extra_info": {},
    }
    result = app.invoke(initial_input)
    messages_out = [
        m.content if hasattr(m, "content") else str(m) for m in result["messages"]
    ]
    return {
        "messages": messages_out,
        "count": result.get("count", 0),
    }


# =========================================================================
# 知识库管理与检索接口
# =========================================================================

@router.post("/knowledge/upload", response_model=DocumentUploadResponse, tags=["Knowledge"])
def upload_document(req: DocumentUploadRequest):
    """上传并智能切分文档内容，入库持久化（无需向量模型）"""
    filename = req.filename or "uploaded.txt"
    doc_type = req.doc_type or "auto"
    if doc_type == "auto":
        doc_type = "markdown" if filename.lower().endswith((".md", ".markdown")) else "text"

    chunker = Chunker()
    store = DocStore()

    doc_id, chunks = chunker.chunk(
        content=req.content,
        filename=filename,
        doc_type=doc_type,
        extra_metadata=req.extra_metadata,
    )

    if not chunks:
        raise HTTPException(status_code=400, detail="文档内容为空或无法提取有效分段")

    count = store.save_document(
        doc_id=doc_id,
        chunks=chunks,
        filename=filename,
        doc_type=doc_type,
    )

    total_chars = sum(c.char_count for c in chunks)

    return DocumentUploadResponse(
        doc_id=doc_id,
        filename=filename,
        chunk_count=count,
        char_count=total_chars,
        message=f"成功将文档切分为 {count} 个规范分片并存入数据库",
    )


@router.get("/knowledge/documents", response_model=List[DocumentItemResponse], tags=["Knowledge"])
def list_documents():
    """获取知识库中所有已持久化的文档列表"""
    store = DocStore()
    docs = store.list_documents()
    return [
        DocumentItemResponse(
            doc_id=d.doc_id,
            filename=d.filename,
            doc_type=d.doc_type,
            total_chunks=d.total_chunks,
            char_count=d.char_count,
            created_at=d.created_at,
        )
        for d in docs
    ]


@router.post("/knowledge/search", response_model=SearchResponse, tags=["Knowledge"])
def search_knowledge(req: SearchRequest):
    """基于关键词对知识库分段进行检索（高效率，免向量化依赖）"""
    store = DocStore()
    raw_results = store.search_chunks(keyword=req.keyword, limit=req.limit or 5)

    items = [
        ChunkItemResponse(
            chunk_id=r["chunk_id"],
            doc_id=r["doc_id"],
            chunk_index=r["chunk_index"],
            title_path=r["title_path"],
            content=r["content"],
            char_count=r["char_count"],
            start_char=r["start_char"],
            end_char=r["end_char"],
        )
        for r in raw_results
    ]

    return SearchResponse(
        keyword=req.keyword,
        total=len(items),
        results=items,
    )
