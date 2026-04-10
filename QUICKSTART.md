# 快速启动指南

## MCP Server 已完成构建！ ✅

### 当前状态
- ✅ MCP Server 代码已实现
- ✅ 类型安全 (TypeScript)
- ✅ 已通过验证测试
- ⏳ FastAPI 后端服务待实现

### 可用工具

| 工具名称 | 功能 | 参数 |
|---------|------|------|
| `knowledge_search` | 智能检索知识库 | query (必需), top_k, category |
| `add_document` | 添加新文档 | file_path (必需) |
| `list_categories` | 列出分类方向 | 无 |
| `get_document` | 获取文档详情 | doc_id (必需) |

### 文件结构
```
knowledge-base-system/
├── mcp-server/
│   ├── dist/              # 编译输出
│   ├── src/
│   │   ├── index.ts       # MCP Server 入口
│   │   ├── verify.ts      # 验证脚本
│   │   ├── types/
│   │   │   └── schemas.ts # 类型定义
│   │   └── tools/
│   │       ├── api-client.ts        # FastAPI 客户端
│   │       ├── knowledge-search.ts  # 搜索工具
│   │       ├── add-document.ts      # 添加文档工具
│   │       ├── list-categories.ts   # 列表分类工具
│   │       └── get-document.ts      # 获取文档工具
│   ├── package.json
│   ├── tsconfig.json
│   └── README.md
```

### 配置 Claude Code

1. 将以下配置添加到你的 `.claude/settings.json`:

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

或者复制配置文件:
```bash
cp .claude/config/mcp-knowledge-base.json .claude/config.local.json
```

2. 重启 Claude Code

### 测试验证

```bash
cd F:/Memory/knowledge-base-system/mcp-server
npm run verify
```

预期输出:
```
🔍 开始验证 MCP Server...
  ✓ 可以导入 4 个工具处理器
  ✓ knowledge_search 工具调用成功
  ✓ add_document 工具调用成功
  ✓ list_categories 工具调用成功
  ✓ get_document 工具调用成功
✅ 所有测试通过！
```

### 注意事项

⚠️ **当前状态**: MCP Server 已就绪，但后端知识库 API (FastAPI) 尚未实现

工具调用会显示错误信息: `无法连接到知识库服务: http://localhost:8000`

**下一步**: 实现 FastAPI 后端服务

### 下一步工作

优先级排序:
1. 🔴 FastAPI 后端实现 (需要 MCP Server 才能工作)
2. 🟡 数据采集模块 (文件监控 + LLM 摘要)
3. 🟢 Chroma 向量库集成
4. 🟢 Agent 实现和测试

选择下一步任务:
- 开始实现 FastAPI 后端
- 先实现单文件处理流程验证原型
