import os
from typing import List
from fastapi import APIRouter, HTTPException
from langchain_core.messages import HumanMessage

from src.config import settings
from src.agents.qa_agent import build_graph, AgentState
from src.llm import is_llm_ready, extract_message_text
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
        "llm_provider": settings.active_llm_provider,
        "model_name": settings.active_model_name,
        "database": settings.db_name,
        "db_host": f"{settings.db_host}:{settings.db_port}",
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
    reply_text = extract_message_text(last_msg)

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
    messages_out = [extract_message_text(m) for m in result["messages"]]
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
    chunks = chunker.chunk(
        content=req.content,
        filename=filename,
        doc_type=doc_type,
    )

    if not chunks:
        raise HTTPException(status_code=400, detail="文档内容为空或无法提取有效分段")

    store = DocStore()
    title = os.path.splitext(filename)[0] or filename
    material_id = store.save_document(
        title=title,
        file_name=filename,
        content=req.content,
        chunks=chunks,
        user_id=req.user_id,
        course_id=req.course_id,
    )

    word_count = sum(c.word_count for c in chunks)

    return DocumentUploadResponse(
        material_id=material_id,
        filename=filename,
        paragraph_count=len(chunks),
        word_count=word_count,
        message=f"成功将文档切分为 {len(chunks)} 个段落并存入数据库",
    )


@router.get("/knowledge/documents", response_model=List[DocumentItemResponse], tags=["Knowledge"])
def list_documents():
    """获取知识库中所有已持久化的文档列表"""
    store = DocStore()
    docs = store.list_documents()
    return [
        DocumentItemResponse(
            id=d.id,
            title=d.title,
            file_name=d.file_name,
            word_count=d.word_count,
            status=d.status,
            paragraph_count=d.paragraph_count,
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
            paragraph_id=r["paragraph_id"],
            material_id=r["material_id"],
            paragraph_index=r["paragraph_index"],
            title_path=r["title_path"],
            content=r["content"],
            word_count=r["word_count"],
        )
        for r in raw_results
    ]

    return SearchResponse(
        keyword=req.keyword,
        total=len(items),
        results=items,
    )
