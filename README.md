# Agent Demo - 智能知识库与 LangGraph Agent

本项目是一个基于 **Python 3.13**、**uv**、**LangGraph**、**FastAPI** 与 **MySQL（SQLAlchemy）** 的模块化智能体与文档检索系统。

经过全新重构，项目遵循清晰的模块化架构，将 **多格式文档（Markdown/PDF/DOCX）解析与智能切分**、**对齐 demo_ceshi 的 MySQL 表存储（免向量化依赖）**、**LangGraph ReAct 智能体（自动调用知识库工具）** 以及 **FastAPI Web 服务** 进行了深度整合。

---

## 🏗️ 架构设计

```
agent_demo/
├── src/                               # 核心源码包
│   ├── config.py                      # 全局环境与配置中心（加载 .env，集中路径与参数）
│   ├── llm.py                         # 共享 LLM 客户端（OpenAI 兼容模型工厂）
│   ├── db.py                          # SQLAlchemy 引擎 / 会话 / 初始化
│   ├── db_models.py                   # MySQL ORM 模型（对齐 demo_ceshi 表）
│   │
│   ├── agents/                        # 多智能体目录（每个 agent 一个子包）
│   │   └── qa_agent/                  # 知识库问答智能体
│   │       ├── graph.py               # LangGraph ReAct 工作流（agent ↔ tools 循环）
│   │       ├── state.py               # AgentState 状态定义（消息增量追加、计数器）
│   │       └── tools.py               # 知识库检索与文档列表工具集
│   │
│   ├── knowledge/                     # 文档处理与存储模块（纯程序化，免 Embedding）
│   │   ├── loaders/                   # 多格式文档加载器（markdown / pdf / docx）
│   │   ├── chunker.py                 # 分块器（标题层级感知、滑动窗口）
│   │   ├── models.py                  # TextChunk / Document / KnowledgePoint / Question
│   │   ├── doc_store.py               # 原始文档库（t_material + t_material_paragraph）
│   │   └── point_store.py             # 知识点库（t_knowledge_point，扩展 content/keywords）
│   │
│   └── api/                           # FastAPI Web 接口服务
│       ├── app.py                     # 应用工厂与 CORS 中间件配置
│       ├── schemas.py                 # Pydantic 请求与响应模型
│       └── routes.py                  # 路由定义（/agent/chat, /knowledge/*, /health）
│
├── examples/                          # 示例与独立运行脚本
│   ├── demo_knowledge.py              # 文档加载、切分与入库测试演示
│   ├── demo_agent.py                  # 智能体命令行交互演示
│   └── sample_data/                   # 示例测试数据
│       └── system_architecture.md     # 样例 Markdown 技术文档
│
├── server.py                          # Web API 服务启动入口
├── pyproject.toml                     # 项目依赖与 Python 版本定义
├── .env.example                       # 环境变量配置模板（含 MySQL 连接）
└── README.md                          # 项目使用说明
```

---

## 🌟 核心特性

1. **多格式文档解析与结构化切分**：
   - 支持 Markdown / PDF / DOCX 文档加载为纯文本。
   - 智能识别 Markdown 标题层级（H1~H6），构建面包屑标题路径（如 `["架构指南", "2.1 切分器"]`）。
   - 保护 ` ``` ` 代码块内的注释（不误判为 Markdown 标题）。
   - 段落对齐 `t_material_paragraph`，用自增 ID + `paragraph_index` 精确定位。
2. **MySQL 存储，对齐 demo_ceshi 表**：
   - 复用 `demo_ceshi` 库（`t_material`、`t_material_paragraph`、`t_knowledge_point`），与 Java 项目共享数据。
   - 采用 SQLAlchemy + 关键词匹配进行高效存储与检索，无需沉重的 Embedding 模型部署与冷启动。
3. **LangGraph 智能体与工具协同**：
   - 智能体通过 ReAct 模式自主决策是否需要调用 `search_knowledge_base` 工具检索事实依据。
   - 接入真实 LLM：在 `.env` 中配置 `OPENAI_API_KEY` 后即可驱动模型自主推理并调用知识库工具。
4. **统一 FastAPI 服务与规范 API**：
   - 提供 `/agent/chat`、`/knowledge/upload`、`/knowledge/documents`、`/knowledge/search` 等接口与 Swagger 在线文档。

---

## 🚀 快速上手

### 1. 全流程自检演示
在根目录下依次执行：
```powershell
# 示例 Markdown 文档解析切分 -> 存入 SQLite -> 检索测试
uv run python -m examples.demo_knowledge

# 触发 LangGraph Agent 问答
uv run python -m examples.demo_agent
```
> 两步将完成文档解析入库与检索，并触发 LangGraph Agent 问答全流程！

### 2. 单独运行各模块演示
```powershell
# 仅运行文档解析分段与知识库入库演示
uv run python -m examples.demo_knowledge

# 仅运行 LangGraph 智能体交互演示
uv run python -m examples.demo_agent
```

### 3. 启动 Web API 服务
```powershell
uv run python server.py
# 或使用 uvicorn
uv run uvicorn server:app --reload --port 8000
```
- 服务访问地址：[http://127.0.0.1:8000](http://127.0.0.1:8000)
- Swagger 接口文档：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 🔑 配置真实大模型（可选）

如需使用真实 OpenAI 或兼容接口（如 DeepSeek、OneAPI、通义千问等）：

1. 复制配置文件模板：
   ```powershell
   copy .env.example .env
   ```
2. 编辑 `.env` 文件：
   ```env
   OPENAI_API_KEY="sk-..."
   OPENAI_BASE_URL="https://api.openai.com/v1"   # 选用中转或第三方兼容 API 时填写
   OPENAI_MODEL_NAME="gpt-4o-mini"
   ```
3. 重新运行 `uv run python -m examples.demo_agent`，Agent 将自动切换为真实模型进行推理并调用知识库。

---

## 📡 常用 API 接口一览

| 方法 | 路径 | 说明 |
| :--- | :--- | :--- |
| `GET` | `/health` | 系统健康检查、模型就绪状态与数据库信息 |
| `POST` | `/agent/chat` | 发送问题给 LangGraph Agent（自动按需调用知识库检索） |
| `POST` | `/knowledge/upload` | 上传 Markdown 或纯文本，自动切分并编号入库 |
| `GET` | `/knowledge/documents` | 获取知识库中已收录的所有文档列表 |
| `POST` | `/knowledge/search` | 基于关键词对知识库切片进行直接检索 |
| `POST` | `/run` | 向后兼容原老版本调用的工作流接口 |
