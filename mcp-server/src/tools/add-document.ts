/**
 * Add Document Tool
 * Handles adding new documents to the knowledge base
 */

import { knowledgeBaseClient } from "./api-client.js";

export async function handleAddDocument(args: any) {
  try {
    const result = await knowledgeBaseClient.addDocument({
      file_path: args.file_path,
    });

    return {
      content: [
        {
          type: "text",
          text: `✅ 文档添加成功\n\n` +
                `文件路径: ${result.file_path}\n` +
                `状态: ${result.status}` +
                (result.doc_id ? `\n文档ID: ${result.doc_id}` : ""),
        },
      ],
    };
  } catch (error) {
    return {
      content: [
        {
          type: "text",
          text: `添加文档失败: ${error instanceof Error ? error.message : String(error)}`,
        },
      ],
      isError: true,
    };
  }
}
