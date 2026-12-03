# Agent Demo - 智能知识库与 LangGraph Agent

本项目是一个基于 **Python 3.13**、**uv**、**LangGraph**、**FastAPI** 与 **SQLite** 的模块化智能体与文档检索系统。

经过全新重构，项目遵循清晰的模块化架构，将 **Markdown/纯文本智能切分与规范编号**、**SQLite 结构化存储（免向量化依赖）**、**LangGraph ReAct 智能体（自动调用知识库工具）** 以及 **FastAPI Web 服务** 进行了深度整合。

---

## 🏗️ 架构设计

```
agent_demo/
├── src/                               # 核心源码包
│   ├── config.py                      # 全局环境与配置中心（加载 .env，集中路径与参数）
│   │
│   ├── knowledge/                     # 知识库与文档解析模块（免 Embedding 依赖）
│   │   ├── models.py                  # TextChunk 与 Document 数据结构
│   │   ├── parser.py                  # Markdown 结构化切分器（代码块保护、标题层级树）
│   │   └── store.py                   # SQLite 持久化管理（事务、级联删除、全文/关键词检索）
│   │
│   ├── agent/                         # LangGraph 智能体工作流模块
│   │   ├── llm.py                     # OpenAI 兼容模型客户端工厂
│   │   ├── state.py                   # AgentState 状态定义（消息增量追加、计数器）
│   │   ├── tools.py                   # Agent 知识库检索与文档列表工具集
│   │   └── graph.py                   # 工作流图构建（真实 LLM ReAct + 工具调用）
│   │
│   └── api/                           # FastAPI Web 接口服务
│       ├── app.py                     # 应用工厂与 CORS 中间件配置
│       ├── schemas.py                 # Pydantic 请求与响应模型
│       └── routes.py                  # 路由定义（/agent/chat, /knowledge/*, /health）
│
├── examples/                          # 示例与独立运行脚本
│   ├── demo_knowledge.py              # 文档解析、编号与入库测试演示
│   ├── demo_agent.py                  # 智能体命令行交互演示
│   └── sample_data/                   # 示例测试数据
│       └── system_architecture.md     # 样例 Markdown 技术文档
│
├── data/                              # 数据库统一存储目录（自动创建，git 已忽略）
│   └── knowledge_base.db
│
├── main.py                            # 统一 CLI 控制台入口（自检、单模块运行、服务启动）
├── server.py                          # Web API 服务启动入口
├── pyproject.toml                     # 项目依赖与 Python 版本定义
├── .env.example                       # 环境变量配置模板
└── README.md                          # 项目使用说明
```

---

## 🌟 核心特性

1. **结构化文档切分与唯一编号**：
   - 智能识别 Markdown 标题层级（H1~H6），构建面包屑标题路径（如 `["架构指南", "2.1 切分器"]`）。
   - 保护 ` ``` ` 代码块内的注释（不误判为 Markdown 标题）。
   - 为每个文本切片生成 `doc_xxx#c0001` 全局唯一编号，精确记录原文字符偏移区间，便于引用溯源。
2. **轻量高效，免向量化依赖**：
   - 采用原生 SQLite + FTS5 全文索引 / 关键词匹配进行高效存储与检索，无需沉重的 Embedding 模型部署与冷启动。
3. **LangGraph 智能体与工具协同**：
   - 智能体通过 ReAct 模式自主决策是否需要调用 `search_knowledge_base` 工具检索事实依据。
   - 接入真实 LLM：在 `.env` 中配置 `OPENAI_API_KEY` 后即可驱动模型自主推理并调用知识库工具。
4. **统一 FastAPI 服务与规范 API**：
   - 提供 `/agent/chat`、`/knowledge/upload`、`/knowledge/documents`、`/knowledge/search` 等接口与 Swagger 在线文档。

---

## 🚀 快速上手

### 1. 一键全流程自检演示
在根目录下直接执行：
```powershell
uv run python main.py
```
> 将自动完成示例 Markdown 文档解析切分 -> 存入 SQLite -> 检索测试 -> 触发 LangGraph Agent 问答全流程！

### 2. 单独运行各模块演示
```powershell
# 仅运行文档解析分段与知识库入库演示
uv run python main.py --knowledge

# 仅运行 LangGraph 智能体交互演示
uv run python main.py --agent
```

### 3. 启动 Web API 服务
```powershell
uv run python main.py --server
# 或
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
3. 重新运行 `uv run python main.py --agent`，Agent 将自动切换为真实模型进行推理并调用知识库。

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
