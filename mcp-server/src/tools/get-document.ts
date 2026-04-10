/**
 * Get Document Tool
 * Handles retrieving full document details
 */

import { knowledgeBaseClient } from "./api-client.js";

export async function handleGetDocument(args: any) {
  try {
    const docId = Number(args.doc_id);
    if (isNaN(docId)) {
      throw new Error("无效的文档ID");
    }

    const document = await knowledgeBaseClient.getDocument({ doc_id: docId });

    let output = `📄 文档详情\n\n`;
    output += `ID: ${document.id}\n`;
    output += `文件名: ${document.file_name}\n`;
    output += `路径: ${document.file_path}\n`;
    output += `分类ID: ${document.category_id}\n`;
    output += `摘要: ${document.summary}\n`;
    if (document.keywords && document.keywords.length > 0) {
      output += `关键字: ${document.keywords.join(", ")}\n`;
    }
    output += `创建时间: ${document.created_at}\n`;

    return {
      content: [
        {
          type: "text",
          text: output,
        },
      ],
    };
  } catch (error) {
    return {
      content: [
        {
          type: "text",
          text: `获取文档失败: ${error instanceof Error ? error.message : String(error)}`,
        },
      ],
      isError: true,
    };
  }
}
