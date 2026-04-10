/**
 * Knowledge Search Tool
 * Handles search requests to the knowledge base
 */

import { knowledgeBaseClient } from "./api-client.js";
import { KnowledgeSearchParams } from "../types/schemas.js";

export async function handleKnowledgeSearch(args: any) {
  try {
    const params: KnowledgeSearchParams = {
      query: args.query,
      top_k: args.top_k || 5,
      category: args.category || undefined,
    };

    const results = await knowledgeBaseClient.search(params);

    return {
      content: [
        {
          type: "text",
          text: formatSearchResults(params.query, results),
        },
      ],
    };
  } catch (error) {
    return {
      content: [
        {
          type: "text",
          text: `搜索失败: ${error instanceof Error ? error.message : String(error)}`,
        },
      ],
      isError: true,
    };
  }
}

function formatSearchResults(query: string, results: any[]): string {
  if (!results || results.length === 0) {
    return `未找到与 "${query}" 相关的内容`;
  }

  let output = `📚 知识库搜索结果: "${query}"\n`;
  output += `找到 ${results.length} 条相关内容\n\n`;

  results.forEach((result, index) => {
    output += `═══ ${index + 1}. ${result.category} ═══\n`;
    output += `📝 摘要: ${result.summary}\n`;
    output += `🎯 相关度: ${(result.score * 100).toFixed(1)}%\n`;
    if (result.keywords && result.keywords.length > 0) {
      output += `🏷️ 匹配关键字: ${result.keywords.join(", ")}\n`;
    }
    output += `📄 源文件: ${result.source_file}\n`;
    output += `\n`;
  });

  return output;
}
