from typing import List, Optional
from pydantic import BaseModel, Field


# === 智能体对话相关 ===

class ChatRequest(BaseModel):
    message: str = Field(..., description="用户输入的提问或指令", example="系统切分流水线的核心目标是什么？")


class ChatResponse(BaseModel):
    reply: str = Field(..., description="Agent 最终回复")
    step_count: int = Field(..., description="工作流执行节点步数")
    history_length: int = Field(..., description="对话历史消息数")


# === 知识库相关 ===

class DocumentUploadRequest(BaseModel):
    content: str = Field(..., description="文档文本内容（支持 Markdown 或纯文本）")
    filename: Optional[str] = Field("uploaded_document.md", description="文件名（用于格式推断与显示）")
    doc_type: Optional[str] = Field("auto", description="文档类型：auto, markdown, text")
    user_id: Optional[int] = Field(1, description="所属学员 ID")
    course_id: Optional[int] = Field(1, description="所属课程 ID")


class DocumentUploadResponse(BaseModel):
    material_id: int = Field(..., description="入库后的资料 ID")
    filename: str
    paragraph_count: int = Field(..., description="切分出的段落数")
    word_count: int = Field(..., description="总字数")
    message: str


class DocumentItemResponse(BaseModel):
    id: int
    title: str
    file_name: str
    word_count: int
    status: str
    paragraph_count: int
    created_at: Optional[str] = None


class SearchRequest(BaseModel):
    keyword: str = Field(..., description="检索关键词", example="SQLite")
    limit: Optional[int] = Field(5, description="最大返回条数", ge=1, le=50)


class ChunkItemResponse(BaseModel):
    paragraph_id: int
    material_id: int
    paragraph_index: int
    title_path: List[str]
    content: str
    word_count: int


class SearchResponse(BaseModel):
    keyword: str
    total: int
    results: List[ChunkItemResponse]
