/**
 * Knowledge Base API Client
 * Handles communication with the FastAPI backend
 */

import {
  KnowledgeSearchParams,
  AddDocumentParams,
  GetDocumentParams,
  SearchResultItem,
  CategoryItem,
  DocumentItem
} from "../types/schemas.js";

const KNOWLEDGE_BASE_URL = process.env.KNOWLEDGE_BASE_URL || "http://localhost:8000";

/**
 * HTTP Client wrapper for the Knowledge Base API
 */
class KnowledgeBaseClient {
  private baseUrl: string;

  constructor(baseUrl: string = KNOWLEDGE_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  private async apiRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;

    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          "Content-Type": "application/json",
          ...options.headers,
        },
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`API request failed (${response.status}): ${errorText}`);
      }

      return (await response.json()) as T;
    } catch (error) {
      if (error instanceof TypeError && error.message.includes("fetch")) {
        throw new Error(
          `无法连接到知识库服务: ${this.baseUrl}\n请确保 FastAPI 服务已启动`
        );
      }
      throw error;
    }
  }

  /**
   * Search the knowledge base
   */
  async search(params: KnowledgeSearchParams): Promise<SearchResultItem[]> {
    return this.apiRequest<SearchResultItem[]>("/api/search", {
      method: "POST",
      body: JSON.stringify(params),
    });
  }

  /**
   * Add a new document
   */
  async addDocument(params: AddDocumentParams): Promise<{ status: string; file_path: string; doc_id?: number }> {
    return this.apiRequest<{ status: string; file_path: string; doc_id?: number }>("/api/documents/add", {
      method: "POST",
      body: JSON.stringify(params),
    });
  }

  /**
   * List all categories
   */
  async listCategories(): Promise<CategoryItem[]> {
    return this.apiRequest<CategoryItem[]>("/api/categories");
  }

  /**
   * Get document details
   */
  async getDocument(params: GetDocumentParams): Promise<DocumentItem> {
    return this.apiRequest<DocumentItem>(`/api/documents/${params.doc_id}`);
  }

  /**
   * Health check
   */
  async healthCheck(): Promise<{ status: string }> {
    return this.apiRequest<{ status: string }>("/api/health");
  }
}

export const knowledgeBaseClient = new KnowledgeBaseClient();
