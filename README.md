# 知识库系统

一个本地知识库检索系统，采用定向分类检索（RAG + 结构化索引），支持智能三阶段检索：**分类 → 关键字 → 向量相似度**。

## ✨ 特性

- 🔍 **三阶段智能检索**：分类 Agent → 关键字 Agent → 相似度 Agent
- 📚 **多格式支持**：PDF、Markdown、TXT、HTML、DOCX
- 🤖 **多模型支持**：OpenAI、DeepSeek、通义千问、Kimi、Ollama 等
- 🎯 **MCP 协议**：无缝集成 Claude Code
- 🔮 **OpenClaw Skill**：完美适配 OpenClaw Agent 框架
- 📂 **自动文件监控**：监听目录变化，自动处理新文档
- 🌐 **FastAPI 服务**：RESTful API，支持外部集成
- 💾 **本地存储**：SQLite + ChromaDB，零云端依赖
- 🔧 **Mock 模式**：无 API 密钥也可运行（测试模式）

---

## 📖 目录

- [快速开始](#快速开始)
- [如何使用](#如何使用)
- [自主添加知识数据](#自主添加知识数据)
- [让 Agent 使用此项目](#让-agent-使用此项目)
  - [Claude Code (MCP)](#claude-code-mcp)
  - [OpenClaw](#openclaw)
  - [其他 Agent 框架](#其他-agent-框架)
- [API 文档](#api-文档)
- [项目结构](#项目结构)
- [配置说明](#配置说明)
- [模型配置](#模型配置)
- [文件监控](#文件监控)

---

## 🚀 快速开始

### 前置要求

- Python 3.9+
- Node.js 18+ (用于 MCP Server)
- 可选：OpenAI API 密钥（用于真实 LLM 功能）

### 安装

#### 1. 克隆项目

```bash
cd knowledge-base-system
```

#### 2. 安装 FastAPI 后端依赖

```bash
cd backend

# 创建虚拟环境
python -m venv myenv312

# 激活虚拟环境
# Windows:
myenv312\Scripts\activate
# Linux/Mac:
source myenv312/bin/activate

# 安装依赖（降级 numpy 以兼容 ChromaDB）
pip install --prefer-binary numpy==1.26.4
pip install -r requirements.txt
```

#### 3. 安装 MCP Server 依赖

```bash
cd ../mcp-server
npm install
npm run build
```

#### 4. 启动服务

```bash
cd ../backend
# 激活虚拟环境后执行
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

服务启动成功后，访问：`http://localhost:8000/docs`

---

## 🎯 如何使用

### 方式一：Claude Code 集成（推荐）

1. 在你的 `.claude/settings.json` 中添加：

```json
{
  "mcpServers": {
    "knowledge-base": {
      "command": "node",
      "args": [
        "F:/Memory/knowledge-base-system/mcp-server/dist/index.js"
      ],
      "env": {
        "KNOWLEDGE_BASE_URL": "http://localhost:8000"
      }
    }
  }
}
```

2. 重启 Claude Code

3. 在对话中使用：

```
用户：查一下 API 限流的文档

Claude 会自动调用 knowledge_search 工具
```

### 方式二：直接调用 API

```bash
# 搜索文档
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"query":"API限流","top_k":3}'

# 获取分类列表
curl http://localhost:8000/api/categories

# 获取文档详情
curl http://localhost:8000/api/documents/1
```

---

## 📚 自主添加知识数据

### 方法一：命令行添加

```bash
# 添加单个文档
curl -X POST http://localhost:8000/api/documents/add \
  -H "Content-Type: application/json" \
  -d '{"file_path":"/path/to/your/document.pdf"}'
```

### 方法二：批量添加

将文档放入 `backend/data/docs/` 目录，然后调用添加接口：

```bash
# 添加目录中的所有文档
for file in /path/to/docs/*; do
  curl -X POST http://localhost:8000/api/documents/add \
    -H "Content-Type: application/json" \
    -d "{\"file_path\":\"$file\"}"
done
```

### 方法三：Python 脚本批量添加

```python
# batch_add.py
import httpx
import os
from pathlib import Path

API_URL = "http://localhost:8000/api/documents/Add"

def add_document(file_path):
    with httpx.Client() as client:
        response = client.post(API_URL, json={"file_path": str(file_path)})
        return response.json()

# 批量添加
docs_dir = Path("./data/docs")
for file in docs_dir.iterdir():
    if file.is_file():
        result = add_document(file)
        print(f"Added {file.name}: {result}")
```

### 支持的文件格式

| 格式 | 扩展名 |
|-----|--------|
| PDF | `.pdf` |
| Markdown | `.md`, `.markdown` |
| 文本 | `.txt` |
| HTML | `.html`, `.htm` |
| Word | `.docx` |

### 数据处理流程

添加文档时，系统会自动：

1. **解析文件**：根据扩展名选择对应解析器
2. **生成摘要**：调用 LLM 生成文档摘要
3. **自动分类**：将文档归类到合适方向
4. **提取关键字**：从摘要和分类中提取关键字
5. **向量化**：生成向量嵌入存入 ChromaDB
6. **建立索引**：保存元数据到 SQLite

---

## 🤖 让 Agent 使用此项目

### Claude Code (原生 MCP)

```json
// .claude/settings.json
{
  "mcpServers": {
    "knowledge-base": {
      "command": "node",
      "args": ["./mcp-server/dist/index.js"],
      "env": {"KNOWLEDGE_BASE_URL": "http://localhost:8000"}
    }
  }
}
```

**可用工具**：
- `knowledge_search(query, top_k?, category?)` - 搜索知识库
- `add_document(file_path)` - 添加文档
- `list_categories()` - 列出分类
- `get_document(doc_id)` - 获取文档详情

### OpenAI Agents

```python
from openai import OpenAI
import httpx

client = OpenAI(api_key="your-key")

def call_knowledge_search(query: str) -> str:
    response = httpx.post(
        "http://localhost:8000/api/search",
        json={"query": query, "top_k": 3}
    )
    results = response.json()
    return "\n".join([r["summary"] for r in results])

# 在 Agent 函数定义中使用
tools = [{
    "type": "function",
    "function": {
        "name": "knowledge_search",
        "description": "搜索本地知识库",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "搜索查询"}
            },
            "required": ["query"]
        }
    }
}]
```

### LangChain Agents

```python
from langchain.agents import Tool
from langchain.agents import initialize_agent
import httpx

def search_knowledge(query: str) -> str:
    response = httpx.post(
        "http://localhost:8000/api/search",
        json={"query": query}
    )
    results = response.json()
    return str(results)

knowledge_tool = Tool(
    name="Knowledge Search",
    func=search_knowledge,
    description="搜索本地知识库获取相关信息"
)

agent = initialize_agent(
    [knowledge_tool],
    llm,
    agent="chat-conversational-react-description",
    verbose=True
)
```

#### AutoGen Agents

```python
import autogen

class KnowledgeRetrieverAgent(autogen.AssistantAgent):
    def describe_task(self):
        return "从知识库中检索相关信息。检索器可以调用搜索API获取文档。"

    def respond(self, message):
        query = message
        # 调用 API
        results = call_knowledge_search(query)
        return f"根据知识库查询：{results}"
```


### OpenClaw

#### 安装 Skill

```bash
cd openclaw
./install.sh      # Linux/Mac
# 或
install.bat       # Windows
```

#### 重启 OpenClaw

```bash
openclaw gateway restart
```

#### 验证 Skill

```bash
openclaw skills list
```

#### 使用方式

在 OpenClow 聊天中：
```
用户: API 的限流策略是什么？
用户: 公司的请假制度有哪些规定？
```

Skill 会自动调用知识库 API 进行检索。

详细说明：[OpenClaw 集成文档](./openclaw/README.md)

---

### 其他 Agent 框架

#### OpenAI Agent

---

## 📡 API 文档

| 端点 | 方法 | 描述 |
|-----|------|------|
| `/api/health` | GET | 健康检查 |
| `/api/search` | POST | 搜索文档 |
| `/api/documents` | GET | 获取文档列表 |
| `/api/documents/{id}` | GET | 获取单个文档 |
| `/api/documents/add` | POST | 添加文档 |
| `/api/categories` | GET | 获取分类列表 |
| `/api/categories/{id}` | GET | 获取分类详情 |
| `/api/ingest/sample` | POST | 添加测试数据 |

### 请求示例

#### 搜索文档

```bash
POST /api/search
Content-Type: application/json

{
  "query": "API限流策略",
  "top_k": 3,
  "category": "技术文档"
}
```

#### 添加文档

```bash
POST /api/documents/add
Content-Type: application/json

{
  "file_path": "/path/to/document.pdf"
}
```

---

## 📁 项目结构

```
knowledge-base-system/
├── mcp-server/              # MCP 协议服务器
│   ├── src/
│   │   ├── index.ts         # 主入口
│   │   ├── tools/           # 工具实现
│   │   └── types/           # 类型定义
│   └── package.json
│
├── backend/                 # FastAPI 后端
│   ├── src/
│   │   ├── main.py          # FastAPI 应用
│   │   ├── config.py        # 配置
│   │   ├── models/          # 数据模型
│   │   ├── storage/         # 存储层 (SQLite + ChromaDB)
│   │   ├── ingestion/       # 数据采集
│   │   │   ├── parsers.py       # 文件解析器
│   │   │   ├── llm_processor.py # LLM 处理
│   │   │   └── service.py       # 采集服务
│   │   ├── agents/          # 检索 Agent
│   │   │   ├── category_agent.py
│   │   │   ├── keyword_agent.py
│   │   │   └── similarity_agent.py
│   │   └── api/             # API 路由
│   ├── data/                # 数据目录
│   │   ├── docs/            # 源文档
│   │   ├── chroma/          # 向量数据库
│   │   └── *.db             # SQLite 数据库
│   └── requirements.txt
│
├── api-claw/                # API-Claw 集成 (可选)
└── README.md
```

---

## ⚙️ 配置说明

### 环境变量

复制 `backend/.env.example` 到 `backend/.env` 并修改：

```bash
# API 配置
API_HOST=0.0.0.0
API_PORT=8000

# LLM 配置（支持多种模型）
LLM_API_KEY=your_api_key_here  # 留空使用 Mock 模式
LLM_MODEL=gpt-4
LLM_BASE_URL=https://api.openai.com/v1

# Embedding 配置
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536

# 目录配置
SOURCE_DIR=./data/docs
DB_PATH=./data/knowledge_base.db
CHROMA_PERSIST_DIR=./data/chroma
```

### 支持的模型

系统支持多种 LLM 服务和本地模型：

- **OpenAI**: GPT-4, GPT-3.5 Turbo
- **国内模型**: DeepSeek, 通义千问, Kimi Moonshot, 智谱ChatGLM, 百度文心
- **Azure OpenAI**: Azure 部署的 OpenAI 模型
- **本地模型**: Ollama, vLLM

详细配置指南请查看：[MODEL_CONFIG.md](./MODEL_CONFIG.md)

### Mock 模式

如果不配置 `LLM_API_KEY` 或设置为空，系统会使用 Mock 模式：
- 摘要：返回文档前 200 字符
- 分类：返回第一个分类
- 关键字：返回前 5 个词
- 嵌入：生成伪随机向量

适合测试和演示，生产环境请配置真实 API 密钥。

---

## 🤖 模型配置

详细的多模型配置指南请查看：[MODEL_CONFIG.md](./MODEL_CONFIG.md)

### 快速配置示例

**OpenAI**:
```bash
LLM_API_KEY=sk-xxxxx
LLM_MODEL=gpt-4
LLM_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-small
```

**DeepSeek** (国内推荐):
```bash
LLM_API_KEY=your_deepseek_key
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com
EMBEDDING_MODEL=deepseek-embedding
```

**Ollama** (本地免费):
```bash
LLM_API_KEY=ollama
LLM_MODEL=llama3:8b
LLM_BASE_URL=http://localhost:11434/v1
EMBEDDING_MODEL=nomic-embed-text
EMBEDDING_DIMENSIONS=768
```

详细说明、完整模型列表和故障排除请参考 [MODEL_CONFIG.md](./MODEL_CONFIG.md)。

---

## 🔍 检索流程

```
用户查询
    ↓
┌────────────────────────────────┐
│  1. 分类 Agent                 │
│     分析语意 → 确定方向        │
└──────────────┬─────────────────┘
               ↓
┌────────────────────────────────┐
│  2. 关键字 Agent               │
│     正则匹配 → 缩小候选        │
└──────────────┬─────────────────┘
               ↓
┌────────────────────────────────┐
│  3. 相似度 Agent               │
│     向量相似度 → 排序结果      │
└──────────────┬─────────────────┘
               ↓
          相关文档列表
```

---

## 📂 文件监控

知识库系统支持自动监控目录变化，实时处理新文档和修改内容。

### 启用文件监控

文件监控需要在 API 服务中启用：

```python
from src.ingestion import file_watcher

# 启动监控
async def start_file_watcher():
    await file_watcher.start(check_interval=5)  # 每5秒检查一次
```

### 工作原理

1. **监控目录**：`backend/data/docs/`
2. **检测事件**：
   - 文件创建：自动解析、摘要、分类、建索引
   - 文件修改：更新文档内容和索引
   - 文件删除：记录删除事件
3. **处理间隔**：默认 5 秒轮询一次

### 测试文件监控

```bash
# 运行测试脚本
cd openclaw
bash skills/knowledge-base/examples/test_file_watcher.sh
```

或手动添加文件：
```bash
# 创建测试文档
cat > backend/data/docs/test.md << 'EOF'
# 测试文档

这是一个测试文档。
EOF

# 等待5-10秒后检查
curl http://localhost:8000/api/documents
```

### 配置监控

在 `backend/.env` 中配置：

```bash
# 监控目录
SOURCE_DIR=./data/docs

# 轮询间隔（秒）
WATCH_INTERVAL=5
```

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可

MIT License

---

## 📧 联系方式

如有问题，请提交 Issue。

---

**项目版本**: 0.1.0
**更新日期**: 2026-04-10
