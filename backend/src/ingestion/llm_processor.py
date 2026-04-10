"""LLM Processor for generating summaries, classifications, and embeddings"""
import openai
from typing import List, Optional
import json

from ..config import settings

# Configure OpenAI client
openai.api_key = settings.llm_api_key
if settings.llm_base_url:
    openai.base_url = settings.llm_base_url


class LLMProcessor:
    """Handles LLM interactions for summary, classification, and embeddings"""

    def __init__(self):
        self.model = settings.llm_model
        self.embedding_model = settings.embedding_model

    async def generate_summary(self, content: str) -> str:
        """Generate a summary of the document content"""

        # Truncate content if too long
        max_content_length = 10000
        if len(content) > max_content_length:
            content = content[:max_content_length] + "..."

        try:
            response = await openai.AsyncClient(api_key=settings.llm_api_key, base_url=settings.llm_base_url).chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一个专业的文档总结助手。请简洁、准确地总结文档的核心内容。"
                    },
                    {
                        "role": "user",
                        "content": f"请总结以下文档的内容：\n\n{content}"
                    }
                ],
                temperature=0.3,
                max_tokens=500
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"Summary generation failed: {str(e)}")

    async def classify_document(self, summary: str, available_categories: List[str]) -> Optional[str]:
        """Classify document into one of the available categories"""

        if not available_categories:
            return None

        categories_str = "、".join(available_categories)

        try:
            response = await openai.AsyncClient(api_key=settings.llm_api_key, base_url=settings.llm_base_url).chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": f"你是一个文档分类助手。请根据文档内容，从以下分类中选择最合适的一个：{categories_str}。"
                    },
                    {
                        "role": "user",
                        "content": f"请将以下文档摘要分类：\n\n{summary}"
                    }
                ],
                temperature=0.1,
                max_tokens=50
            )
            result = response.choices[0].message.content.strip()

            # Extract category name from response
            for category in available_categories:
                if category in result:
                    return category

            return result
        except Exception as e:
            raise Exception(f"Classification failed: {str(e)}")

    async def extract_keywords(self, summary: str, count: int = 5) -> List[str]:
        """Extract keywords from summary"""

        try:
            response = await openai.AsyncClient(api_key=settings.llm_api_key, base_url=settings.llm_base_url).chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": f"你是一个关键字提取助手。请从文档中提取{count}个最重要的关键字。"
                    },
                    {
                        "role": "user",
                        "content": f"请从以下文档摘要中提取关键字，用空格分隔：\n\n{summary}"
                    }
                ],
                temperature=0.3,
                max_tokens=100
            )
            result = response.choices[0].message.content.strip()

            # Parse keywords
            keywords = [kw.strip() for kw in result.split() if kw.strip()]
            return keywords[:count]
        except Exception as e:
            raise Exception(f"Keyword extraction failed: {str(e)}")

    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding vector for text"""

        try:
            response = await openai.AsyncClient(api_key=settings.llm_api_key, base_url=settings.llm_base_url).embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            raise Exception(f"Embedding generation failed: {str(e)}")


class MockLLMProcessor(LLMProcessor):
    """Mock LLM processor for testing without API key"""

    async def generate_summary(self, content: str) -> str:
        """Generate a mock summary"""
        preview = content[:200] if len(content) > 200 else content
        return f"[模拟摘要] {preview}..."

    async def classify_document(self, summary: str, available_categories: List[str]) -> Optional[str]:
        """Always return first category for mock"""
        return available_categories[0] if available_categories else None

    async def extract_keywords(self, summary: str, count: int = 5) -> List[str]:
        """Extract mock keywords"""
        words = summary.split()
        return [w.strip("，。、！？") for w in words[:count] if len(w) > 1]

    async def generate_embedding(self, text: str) -> List[float]:
        """Generate a mock embedding"""
        import hashlib
        # Generate a pseudo-random embedding based on text
        hash_obj = hashlib.md5(text.encode())
        hex_digest = hash_obj.hexdigest()

        embedding = []
        for i in range(0, len(hex_digest), 8):
            value = int(hex_digest[i:i+8], 16) / 0xFFFFFFFF
            embedding.append(value)

        # Pad or truncate to the correct dimension
        target_dim = settings.embedding_dimensions
        if len(embedding) < target_dim:
            embedding.extend([0.0] * (target_dim - len(embedding)))
        else:
            embedding = embedding[:target_dim]

        return embedding


# Check if we should use mock processor
should_use_mock = not settings.llm_api_key or settings.llm_api_key == "your_api_key_here"

# Global processor instance
llm_processor = MockLLMProcessor() if should_use_mock else LLMProcessor()
