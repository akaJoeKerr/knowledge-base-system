"""Ingestion service for processing files into the knowledge base"""
from pathlib import Path
from typing import Optional
import asyncio

from .parsers import parser_factory
from .llm_processor import llm_processor
from ..storage import storage_manager, vector_store_manager
from ..config import settings


class IngestionService:
    """Service for ingesting files into the knowledge base"""

    def __init__(self):
        self.parser = parser_factory
        self.llm = llm_processor

    async def process_file(self, file_path: str) -> dict:
        """Process a file and add it to the knowledge base"""

        try:
            # Validate file
            path = Path(file_path)
            if not path.exists():
                return {
                    "status": "error",
                    "message": f"File not found: {file_path}"
                }

            if not path.is_file():
                return {
                    "status": "error",
                    "message": f"Not a file: {file_path}"
                }

            # Check file size
            file_size = path.stat().st_size
            if file_size > settings.max_file_size_mb * 1024 * 1024:
                return {
                    "status": "error",
                    "message": f"File too large: {file_size} bytes (max: {settings.max_file_size_mb}MB)"
                }

            # Check if already exists
            existing_doc = await storage_manager.get_document_by_path(str(path.absolute()))
            if existing_doc:
                return {
                    "status": "exists",
                    "doc_id": existing_doc["id"],
                    "message": f"Document already exists: {file_path}"
                }

            # Parse file
            content = self.parser.parse_file(str(path))

            if not content:
                return {
                    "status": "error",
                    "message": f"Failed to parse file or empty content: {file_path}"
                }

            # Generate summary
            summary = await self.llm.generate_summary(content)

            # Get available categories
            categories = await storage_manager.get_all_categories()
            category_names = [cat["name"] for cat in categories]

            # Classify document
            category_name = await self.llm.classify_document(summary, category_names)
            category_id = None

            if category_name:
                category = await storage_manager.get_category_by_name(category_name)
                if category:
                    category_id = category["id"]

            # Extract keywords
            keywords = await self.llm.extract_keywords(summary)

            # Generate embedding
            embedding = await self.llm.generate_embedding(summary)

            # Create document record
            doc_id = await storage_manager.create_document(
                file_path=str(path.absolute()),
                file_name=path.name,
                file_type=path.suffix.lstrip('.'),
                file_size=file_size,
                summary=summary,
                content=content,
                category_id=category_id,
                keywords=keywords
            )

            # Add to vector store
            metadata = {
                "doc_id": doc_id,
                "category_id": category_id,
                "file_path": str(path.absolute()),
                "file_type": path.suffix.lstrip('.'),
                "category_name": category_name or "未分类"
            }

            await vector_store_manager.add_document(
                doc_id=doc_id,
                summary=summary,
                embedding=embedding,
                metadata=metadata
            )

            return {
                "status": "success",
                "doc_id": doc_id,
                "file_path": str(path.absolute()),
                "category": category_name or "未分类",
                "summary_length": len(summary),
                "keyword_count": len(keywords)
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to process file: {str(e)}"
            }

    async def add_sample_data(self):
        """Add sample categories and documents for testing"""

        # Check if categories exist
        categories = await storage_manager.get_all_categories()
        if not categories:
            # Create sample categories
            await storage_manager.create_category(
                name="技术文档",
                description="技术相关的文档和说明",
                keywords=["API", "接口", "代码", "编程", "开发", "数据库", "算法", "架构"]
            )

            await storage_manager.create_category(
                name="产品管理",
                description="产品规划、需求分析、用户反馈等",
                keywords=["需求", "用户", "反馈", "规划", "路线图", "功能", "版本"]
            )

            await storage_manager.create_category(
                name="公司制度",
                description="公司规章制度和管理文档",
                keywords=["制度", "规定", "流程", "政策", "手册", "指南"]
            )

            # Add keywords to categories
            for category in await storage_manager.get_all_categories():
                await storage_manager.add_category_keywords(
                    category_id=category["id"],
                    keywords=category["keywords"],
                    priority=1
                )

        # Check if any documents exist
        docs = await storage_manager.search_documents(limit=1)
        if not docs:
            # Add sample documents (in a real system, read from SOURCE_DIR)
            sample_docs = [
                {
                    "file_name": "API限流策略.md",
                    "content": """
# API 限流策略

本文档介绍了系统中的API限流策略，旨在保护系统免受恶意攻击和过载。

## 限流算法

我们采用令牌桶算法作为主要的限流机制。每个API端点都有一个令牌桶，令牌以固定速率添加。
当请求到达时，如果桶中有足够的令牌，请求被允许处理，否则被拒绝。

## 配置参数

- 令牌生成速率：每秒10个令牌
- 桶容量：50个令牌
- 超时时间：5秒

## 使用建议

1. 在前端实现退避重试策略
2. 限制单个客户端的请求频率
3. 对关键API提供更高的限流阈值
                    """.strip()
                },
                {
                    "file_name": "用户反馈收集流程.md",
                    "content": """
# 用户反馈收集流程

本文档定义了产品团队收集和处理用户反馈的标准流程。

## 收集渠道

1. 应用内反馈表单
2. 客户工单系统
3. 社交媒体监控
4. 用户调研问卷

## 处理流程

1. 反馈自动分类
2. 优先级评估
3. 分配给产品经理
4. 纳入路线图
5. 反馈给用户

## 响应时间目标

- 高优先级：24小时内
- 中优先级：72小时内
- 低优先级：一周内
                    """.strip()
                },
                {
                    "file_name": "公司请假制度.md",
                    "content": """
# 公司请假制度

本文档规定了员工请假的标准流程和规范。

## 请假类型

1. 年假：根据工作年限每年5-15天
2. 病假：需提供医疗证明，全额薪资
3. 事假：每年最多10天，扣薪
4. 婚假：3天，需提供结婚证明
5. 产假：女性员工享受98天产假

## 审批流程

1. 提前在OA系统中提交申请
2. 部门经理审批
3. HR确认假期类型和天数
4. 系统自动记录

## 注意事项

- 节假日期间请提前一周申请
- 连续请假超过3天需提前两周申请
- 特殊情况可向总经理直接申请
                    """.strip()
                }
            ]

            for doc in sample_docs:
                # Use mock processing
                result = await self._process_sample_document(doc["file_name"], doc["content"])
                if result["doc_id"]:
                    return True

        return False

    async def _process_sample_document(self, file_name: str, content: str):
        """Process a sample document for testing"""

        try:
            # Generate summary
            summary = await self.llm.generate_summary(content)

            # Get available categories
            categories = await storage_manager.get_all_categories()
            category_names = [cat["name"] for cat in categories]

            # Classify document
            category_name = await self.llm.classify_document(summary, category_names)
            category_id = None

            if category_name:
                category = await storage_manager.get_category_by_name(category_name)
                if category:
                    category_id = category["id"]

            # Extract keywords
            keywords = await self.llm.extract_keywords(summary)

            # Generate embedding
            embedding = await self.llm.generate_embedding(summary)

            # Create document record
            doc_id = await storage_manager.create_document(
                file_path=f"./data/docs/{file_name}",
                file_name=file_name,
                file_type="md",
                file_size=len(content),
                summary=summary,
                content=content,
                category_id=category_id,
                keywords=keywords
            )

            # Add to vector store
            metadata = {
                "doc_id": doc_id,
                "category_id": category_id,
                "file_path": f"./data/docs/{file_name}",
                "file_type": "md",
                "category_name": category_name or "未分类"
            }

            await vector_store_manager.add_document(
                doc_id=doc_id,
                summary=summary,
                embedding=embedding,
                metadata=metadata
            )

            return {"doc_id": doc_id, "category": category_name}

        except Exception as e:
            print(f"Failed to process sample document: {e}")
            return {"doc_id": None}


# Global ingestion service instance
ingestion_service = IngestionService()
