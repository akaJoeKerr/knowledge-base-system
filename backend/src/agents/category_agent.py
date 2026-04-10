"""Category Agent - Handles classification and direction selection"""
import re
from typing import List, Optional, Dict

from ..storage import storage_manager
from ..ingestion.llm_processor import llm_processor


class CategoryAgent:
    """Agent for determining the category/direction of a query"""

    def __init__(self):
        self.storage = storage_manager
        self.llm = llm_processor

    async def classify(self, query: str) -> Optional[str]:
        """Classify query into a category direction"""

        # 1. Get all available categories
        categories = await self.storage.get_all_categories()
        if not categories:
            return None

        # 2. Try keyword matching first (fast path)
        matched_category = await self._match_by_keywords(query, categories)
        if matched_category:
            return matched_category

        # 3. Use LLM for classification (more accurate)
        category_names = [cat["name"] for cat in categories]
        classified_name = await self.llm.classify_document(query, category_names)

        if classified_name and classified_name in category_names:
            return classified_name

        # 4. Default to first category
        return categories[0]["name"] if categories else None

    async def _match_by_keywords(self, query: str, categories: List[Dict]) -> Optional[str]:
        """Match query against category keywords"""

        # Normalize query (lowercase)
        normalized_query = query.lower()

        # Score each category based on keyword matches
        scored_categories = []

        for category in categories:
            score = 0
            keywords = category.get("keywords", [])

            for keyword in keywords:
                # Add score for exact word match
                if re.search(rf'\b{keyword.lower()}\b', normalized_query):
                    score += 2

                # Add partial match score
                if keyword.lower() in normalized_query:
                    score += 1

            if score > 0:
                scored_categories.append((category["name"], score))

        # Return category with highest score
        if scored_categories:
            scored_categories.sort(key=lambda x: x[1], reverse=True)
            return scored_categories[0][0]

        return None

    async def get_category_details(self, category_name: str) -> Optional[Dict]:
        """Get details for a specific category"""
        return await self.storage.get_category_by_name(category_name)


# Global category agent instance
category_agent = CategoryAgent()
