"""Keyword Agent - Handles exact keyword matching"""
import re
from typing import List, Optional, Dict, Set

from ..storage import storage_manager


class KeywordAgent:
    """Agent for matching keywords in queries"""

    def __init__(self):
        self.storage = storage_manager

    async def match(self, query: str, category_name: Optional[str] = None) -> List[str]:
        """Match keywords in query, optionally filtered by category"""

        # Get category
        category = None
        if category_name:
            category = await self.storage.get_category_by_name(category_name)

        if not category:
            # If no category specified, search across all categories
            categories = await self.storage.get_all_categories()
            all_keywords = []
            for cat in categories:
                all_keywords.extend(cat.get("keywords", []))
            keywords_set = list(set(all_keywords))
        else:
            keywords_set = category.get("keywords", [])

        # Normalize query
        normalized_query = query.lower()

        # Find matching keywords
        matched_keywords = []
        for keyword in keywords_set:
            # Use word boundary matching for better accuracy
            pattern = rf'\b{re.escape(keyword.lower())}\b'
            if re.search(pattern, normalized_query):
                matched_keywords.append(keyword)

        return matched_keywords

    async def match_documents(self, query: str, keywords: List[str], category_id: Optional[int] = None) -> Set[int]:
        """Match keywords against document keywords and return matching document IDs"""

        if not keywords:
            return set()

        # Get documents with matching keywords
        docs = await self.storage.search_documents(
            category_id=category_id,
            keywords=keywords,
            limit=100
        )

        return {doc["id"] for doc in docs}

    async def get_keywords_regex_patterns(self, category_name: str) -> List[str]:
        """Get regex patterns for a category's keywords"""

        keywords_data = await self.storage.get_keywords_by_category(
            await self._get_category_id(category_name)
        )

        return [kw["regex_pattern"] for kw in keywords_data]

    async def _get_category_id(self, category_name: str) -> Optional[int]:
        """Get category ID by name"""
        category = await self.storage.get_category_by_name(category_name)
        return category["id"] if category else None


# Global keyword agent instance
keyword_agent = KeywordAgent()
