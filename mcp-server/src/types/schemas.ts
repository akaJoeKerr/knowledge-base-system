/**
 * MCP Tool Parameter Schemas
 */

export const TOOL_SCHEMAS = {
  knowledgeSearch: {
    type: "object" as const,
    properties: {
      query: {
        type: "string" as const,
        description: "检索查询文本"
      },
      top_k: {
        type: "number" as const,
        description: "返回结果数量，默认5",
        default: 5
      },
      category: {
        type: "string" as const,
        description: "指定分类方向（可选），如：技术、产品、管理"
      }
    },
    required: ["query"]
  } as const,

  addDocument: {
    type: "object" as const,
    properties: {
      file_path: {
        type: "string" as const,
        description: "文档文件路径"
      }
    },
    required: ["file_path"]
  } as const,

  listCategories: {
    type: "object" as const,
    properties: {},
    required: []
  } as const,

  getDocument: {
    type: "object" as const,
    properties: {
      doc_id: {
        type: "number" as const,
        description: "文档ID"
      }
    },
    required: ["doc_id"]
  } as const
} as const;

/**
 * Search Request Parameters
 */
export interface KnowledgeSearchParams {
  query: string;
  top_k?: number;
  category?: string;
}

/**
 * Add Document Parameters
 */
export interface AddDocumentParams {
  file_path: string;
}

/**
 * Get Document Parameters
 */
export interface GetDocumentParams {
  doc_id: number;
}

/**
 * Search Result Item
 */
export interface SearchResultItem {
  summary: string;
  category: string;
  score: number;
  source_file: string;
  keywords: string[];
  doc_id: number;
}

/**
 * Category Item
 */
export interface CategoryItem {
  id: number;
  name: string;
  description: string;
  keywords: string[];
}

/**
 * Document Item
 */
export interface DocumentItem {
  id: number;
  file_name: string;
  file_path: string;
  summary: string;
  category_id: number;
  keywords: string[];
  created_at: string;
}
