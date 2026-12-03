from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


# === 智能体对话相关 ===

class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入的提问或指令", example="系统切分流水线的核心目标是什么？")
    mock: Optional[bool] = Field(None, description="是否强制使用离线 Mock 模式（默认由是否配置 API Key 决定）")


class ChatResponse(BaseModel):
    reply: str = Field(..., description="Agent 最终回复")
    step_count: int = Field(..., description="工作流执行节点步数")
    is_mock: bool = Field(..., description="本次执行是否处于 Mock 模式")
    history_length: int = Field(..., description="对话历史消息数")


# === 知识库相关 ===

class DocumentUploadRequest(BaseModel):
    content: str = Field(..., description="文档文本内容（支持 Markdown 或纯文本）")
    filename: Optional[str] = Field("uploaded_document.md", description="文件名（用于格式推断与显示）")
    doc_type: Optional[str] = Field("auto", description="文档类型：auto, markdown, text")
    extra_metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="额外自定义元数据")


class DocumentUploadResponse(BaseModel):
    doc_id: str
    filename: str
    chunk_count: int
    char_count: int
    message: str


class DocumentItemResponse(BaseModel):
    doc_id: str
    filename: str
    doc_type: str
    total_chunks: int
    char_count: int
    created_at: Optional[str] = None


class SearchRequest(BaseModel):
    keyword: str = Field(..., description="检索关键词", example="SQLite")
    limit: Optional[int] = Field(5, description="最大返回条数", ge=1, le=50)


class ChunkItemResponse(BaseModel):
    chunk_id: str
    doc_id: str
    chunk_index: int
    title_path: List[str]
    content: str
    char_count: int
    start_char: int
    end_char: int


class SearchResponse(BaseModel):
    keyword: str
    total: int
    results: List[ChunkItemResponse]
