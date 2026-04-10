/**
 * Knowledge Base MCP Server
 *
 * MCP Server for local knowledge base integration with Claude Code
 *
 * This server provides tools for:
 * - Searching knowledge base with intelligent directional classification
 * - Adding new documents
 * - Listing categories
 * - Retrieving document details
 */

import { Server } from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from "@modelcontextprotocol/sdk/types.js";

import { TOOL_SCHEMAS } from "./types/schemas.js";

import { handleKnowledgeSearch } from "./tools/knowledge-search.js";
import { handleAddDocument } from "./tools/add-document.js";
import { handleListCategories } from "./tools/list-categories.js";
import { handleGetDocument } from "./tools/get-document.js";

/**
 * MCP Server Initialization
 */
function createServer() {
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

  // Register tool listing handler
  server.setRequestHandler(ListToolsRequestSchema, async () => {
    return {
      tools: [
        {
          name: "knowledge_search",
          description: "基于定向分类检索本地知识库，返回相关文档摘要和原文引用。支持智能分类、关键字匹配和向量相似度搜索。",
          inputSchema: TOOL_SCHEMAS.knowledgeSearch,
        },
        {
          name: "add_document",
          description: "向知识库添加新文档。系统会自动解析文件内容、生成摘要、分类并建立索引。",
          inputSchema: TOOL_SCHEMAS.addDocument,
        },
        {
          name: "list_categories",
          description: "列出知识库中所有可用的分类方向，包括每个分类的描述和关键字。",
          inputSchema: TOOL_SCHEMAS.listCategories,
        },
        {
          name: "get_document",
          description: "根据文档ID获取完整的文档详情信息。",
          inputSchema: TOOL_SCHEMAS.getDocument,
        },
      ],
    };
  });

  // Register tool call handler
  server.setRequestHandler(CallToolRequestSchema, async (request) => {
    const { name, arguments: args } = request.params;

    try {
      switch (name) {
        case "knowledge_search":
          return await handleKnowledgeSearch(args);
        case "add_document":
          return await handleAddDocument(args);
        case "list_categories":
          return await handleListCategories();
        case "get_document":
          return await handleGetDocument(args);
        default:
          throw new Error(`未知工具: ${name}`);
      }
    } catch (error) {
      return {
        content: [
          {
            type: "text",
            text: `工具执行错误: ${error instanceof Error ? error.message : String(error)}`,
          },
        ],
        isError: true,
      };
    }
  });

  // Error handling
  server.onerror = (error) => {
    console.error(`[MCP Server Error] ${error}`);
  };

  return server;
}

/**
 * Server startup
 */
async function main() {
  const server = createServer();

  // Create stdio transport
  const transport = new StdioServerTransport();

  // Connect to transport
  await server.connect(transport);

  // Log to stderr (so it doesn't interfere with stdout MCP communication)
  console.error("✓ Knowledge Base MCP Server is running");
  console.error(`✓ Connected to Knowledge Base API: ${process.env.KNOWLEDGE_BASE_URL || "http://localhost:8000"}`);
  console.error(`✓ Available tools: knowledge_search, add_document, list_categories, get_document`);
}

// Start the server
main().catch((error) => {
  console.error("Failed to start MCP Server:", error);
  process.exit(1);
});
