/**
 * List Categories Tool
 * Handles listing all available categories
 */

import { knowledgeBaseClient } from "./api-client.js";

export async function handleListCategories() {
  try {
    const categories = await knowledgeBaseClient.listCategories();

    if (!categories || categories.length === 0) {
      return {
        content: [
          {
            type: "text",
            text: "知识库中暂无分类方向",
          },
        ],
      };
    }

    let output = `📂 知识库分类方向 (${categories.length}个)\n\n`;

    categories.forEach((cat, index) => {
      output += `${index + 1}. ${cat.name}\n`;
      if (cat.description) {
        output += `   描述: ${cat.description}\n`;
      }
      if (cat.keywords && cat.keywords.length > 0) {
        output += `   关键字: ${cat.keywords.join(", ")}\n`;
      }
      output += `\n`;
    });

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
          text: `获取分类失败: ${error instanceof Error ? error.message : String(error)}`,
        },
      ],
      isError: true,
    };
  }
}
