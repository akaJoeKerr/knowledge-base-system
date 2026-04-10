# 知识库系统 Agent 集成方案

## 一、集成目标

将本地知识库系统封装成标准化的 Agent 能力/工具，可无缝接入：
- **Claude Code** (通过 MCP 协议)
- **OpenClaw** (通过工具接口)

---

## 二、集成架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Agent 框架层                                       │
│  ┌──────────────┐                   ┌──────────────┐                    │
│  │  Claude Code │                   │   OpenClaw   │                    │
│  │    (MCP)     │                   │  (Tool API)  │                    │
│  └──────┬───────┘                   └──────┬───────┘                    │
└─────────┼──────────────────────────────────┼─────────────────────────────┘
          │                                  │
          │              MCP 协议            │
          └──────────────┬───────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      MCP Server 适配层                                   │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │                    Knowledge Base MCP Server                    │  │
│  │                        (TypeScript / Python)                    │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      知识库核心服务                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                    │
│  │  FastAPI     │  │  Chroma      │  │  SQLite      │                    │
│  │  (工具暴露)   │  │  (向量搜索)  │  │  (元数据)    │                    │
│  └──────────────┘  └──────────────┘  └──────────────┘                    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 三、协议适配策略

### 3.1 Claude Code 集成 (MCP 协议)

**MCP (Model Context Protocol)** 是 Anthropic 的标准代理工具集成协议。

```typescript
// MCP 工具定义标准格式
{
  "name": "knowledge_search",
  "description": "基于定向分类检索本地知识库，支持文档摘要、分类方向检索和关键字匹配",
  "inputSchema": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "用户查询或对话上下文"
      },
      "top_k": {
        "type": "number",
        "description": "返回结果数量，默认5",
        "default": 5
      },
      "category": {
        "type": "string",
        "description": "指定分类方向，可选"
      }
    },
    "required": ["query"]
  }
}
```

#### MCP Server 实现 (TypeScript)

```typescript
// src/mcp-server/index.ts
import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

const server = new Server(
  {
    name: "knowledge-base-mcp-server",
    version: "0.1.0",
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

// 注册工具
server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: [
      {
        name: "knowledge_search",
        description: "搜索本地知识库，返回相关文档摘要和原文引用",
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "检索查询文本"
            },
            top_k: {
              type: "number",
              description: "返回结果数量，默认5",
              default: 5
            },
            category: {
              type: "string",
              description: "指定分类方向（可选），如：技术、产品、管理"
            }
          },
          required: ["query"]
        }
      },
      {
        name: "add_document",
        description: "向知识库添加新文档",
        inputSchema: {
          type: "object",
          properties: {
            file_path: {
              type: "string",
              description: "文档文件路径"
            }
          },
          required: ["file_path"]
        }
      },
      {
        name: "list_categories",
        description: "列出所有知识库分类方向",
        inputSchema: {
          type: "object",
          properties: {}
        }
      }
    ],
  };
});

// 处理工具调用
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  switch (name) {
    case "knowledge_search":
      return await knowledgeSearch(args);
    case "add_document":
      return await addDocument(args);
    case "list_categories":
      return await listCategories();
    default:
      throw new Error(`Unknown tool: ${name}`);
  }
});

async function knowledgeSearch(args: any) {
  // 调用 FastAPI 后端服务
  const response = await fetch("http://localhost:8000/api/search", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(args)
  });

  const results = await response.json();

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(results, null, 2)
      }
    ]
  };
}

async function addDocument(args: any) {
  const response = await fetch("http://localhost:8000/api/documents/add", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(args)
  });

  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(await response.json(), null, 2)
      }
    ]
  };
}

async function listCategories() {
  const response = await fetch("http://localhost:8000/api/categories");
  return {
    content: [
      {
        type: "text",
        text: JSON.stringify(await response.json(), null, 2)
      }
    ]
  };
}

// 启动 MCP Server
async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error("Knowledge Base MCP Server running");
}

main();
```

#### Claude Code 配置

```json
// .claude/settings.json
{
  "mcpServers": {
    "knowledge-base": {
      "command": "node",
      "args": [
        "/path/to/knowledge-base-server/dist/index.js"
      ],
      "env": {
        "KNOWLEDGE_BASE_URL": "http://localhost:8000"
      }
    }
  }
}
```

---

### 3.2 OpenClaw 集成

假设 OpenClaw 使用类似的工具接口模式：

```python
# tools/knowledge_base_tool.py
from typing import Dict, Any, List
import json

class KnowledgeBaseTool:
    """本地知识库检索工具"""

    def __init__(self, api_url: str = "http://localhost:8000"):
        self.api_url = api_url

    def get_definition(self) -> Dict[str, Any]:
        """返回工具定义，供 OpenClaw Agent 注册使用"""
        return {
            "name": "knowledge_search",
            "description": "基于定向分类检索本地知识库，返回相关文档摘要和原文引用",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "检索查询文本"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "返回结果数量，默认5",
                        "default": 5
                    },
                    "category": {
                        "type": "string",
                        "description": "指定分类方向（可选）"
                    }
                },
                "required": ["query"]
            },
            "returns": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "summary": {"type": "string", "description": "文档摘要"},
                        "category": {"type": "string", "description": "所属分类"},
                        "score": {"type": "number", "description": "相关度得分"},
                        "source_file": {"type": "string", "description": "原始文件路径"},
                        "keywords": {"type": "array", "items": {"type": "string"}, "description": "匹配的关键字"}
                    }
                }
            }
        }

    async def execute(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """执行工具调用"""
        import aiohttp

        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.api_url}/api/search",
                json=args
            ) as response:
                return await response.json()

# OpenClaw Agent 注册示例
# import openclaw
# openclaw.agent.register_tool(KnowledgeBaseTool())
```

---

## 四、统一工具 API

无论通过 Claude Code MCP 还是 OpenClaw 调用，最终都调用统一的 FastAPI 后端：

```python
# src/api/tools.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/api", tags=["tools"])

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    category: Optional[str] = None

class SearchResult(BaseModel):
    summary: str
    category: str
    score: float
    source_file: str
    keywords: List[str]

@router.post("/search")
async def search_knowledge_base(request: SearchRequest) -> List[SearchResult]:
    """统一的知识库检索接口"""
    try:
        # 1. 分类 Agent
        category = request.category or await category_agent.classify(request.query)

        # 2. 关键字 Agent
        keywords = await keyword_agent.match(request.query, category)

        # 3. 相似度 Agent
        results = await similarity_agent.search(
            query=request.query,
            category=category,
            keywords=keywords,
            top_k=request.top_k
        )

        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class AddDocumentRequest(BaseModel):
    file_path: str

@router.post("/documents/add")
async def add_document(request: AddDocumentRequest):
    """添加新文档到知识库"""
    # 触发文件解析、摘要、分类、向量化流程
    await ingestion_service.process_file(request.file_path)
    return {"status": "success", "file_path": request.file_path}

@router.get("/categories")
async def list_categories():
    """列出所有分类方向"""
    return await storage_service.get_categories()
```

---

## 五、工具能力清单

| 工具名称 | 功能 | 输入参数 | 输出 |
|---------|------|----------|------|
| `knowledge_search` | 智能检索知识库 | query, top_k?, category? | 相关文档列表 |
| `add_document` | 添加文档 | file_path | 处理状态 |
| `list_categories` | 列出分类方向 | 无 | 分类列表 |
| `get_document` | 获取完整文档 | doc_id | 文档内容 |
| `update_category` | 更新分类方向 | category_id, keywords | 更新结果 |
| `search_by_keywords` | 关键字精确搜索 | keywords, category? | 匹配结果 |

---

## 六、Agent 会话示例

### Claude Code 会话

```
User: 查一下我们的产品手册中关于API限流的内容

Claude Code (已集成知识库工具):
[调用 knowledge_search 工具] query: "API限流", category: "产品管理"

工具返回:
{
  "results": [
    {
      "summary": "本文档介绍了API限流策略，包括令牌桶算法、漏桶算法，以及配置参数说明。",
      "category": "技术文档",
      "score": 0.92,
      "source_file": "/docs/api-rate-limiting.md",
      "keywords": ["限流", "令牌桶", "QPS", "阈值"]
    }
  ]
}

Claude Code: 根据产品文档，API限流主要采用以下策略...
```

### OpenClaw 会话

```
User: 知识库里有什么关于团队建设的内容？

OpenClaw Agent:
[调用 knowledge_search 工具] query: "团队建设", top_k: 3

工具返回:
[...]

OpenClaw Agent: 知识库中找到以下关于团队建设的内容...
```

---

## 七、项目目录结构

```
knowledge-base/
├── mcp-server/                   # MCP 协议适配层
│   ├── src/
│   │   ├── index.ts             # MCP Server 入口
│   │   ├── tools/
│   │   │   ├── knowledge.search.ts
│   │   │   └── document.add.ts
│   │   └── types/
│   │       └── schemas.ts
│   ├── package.json
│   └── tsconfig.json
├── openclaw-tools/              # OpenClaw 工具适配层
│   ├── knowledge_base_tool.py
│   └── __init__.py
├── src/
│   ├── api/
│   │   ├── main.py              # FastAPI 主应用
│   │   └── tools/               # 统一工具 API
│   ├── agents/                  # Agent 层
│   ├── ingestion/               # 数据采集
│   └── storage/                 # 存储层
└── config/
    ├── claude-code.json         # Claude Code 配置示例
    ├── openclaw.json            # OpenClaw 配置示例
    └── settings.yaml            # 主配置
```

---

## 八、快速集成指南

### 8.1 集成到 Claude Code

1. 构建 MCP Server：
```bash
cd mcp-server
npm install
npm run build
```

2. 配置 Claude Code：
```json
// .claude/settings.json
{
  "mcpServers": {
    "knowledge-base": {
      "command": "node",
      "args": ["$(pwd)/mcp-server/dist/index.js"],
      "env": {
        "KNOWLEDGE_BASE_URL": "http://localhost:8000"
      }
    }
  }
}
```

3. 启动知识库服务：
```bash
python src/api/main.py
```

4. Claude Code 中即可直接调用知识库工具

---

### 8.2 集成到 OpenClaw

```python
from openclaw_tools.knowledge_base_tool import KnowledgeBaseTool

tool = KnowledgeBaseTool(api_url="http://localhost:8000")
openclaw.agent.register_tool(tool)
```

---

**文档版本**: v1.0
**创建日期**: 2026-04-10
