"""Storage Manager - Handles SQLite database operations"""
import sqlite3
import json
import aiosqlite
from typing import List, Optional, Dict
from datetime import datetime
from contextlib import asynccontextmanager

from ..config import settings


class StorageManager:
    """Manages SQLite database operations"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.db_path

    async def initialize(self):
        """Initialize database schema"""
        async with aiosqlite.connect(self.db_path) as db:
            await self._create_tables(db)
            await db.commit()

    async def _create_tables(self, db: aiosqlite.Connection):
        """Create all database tables"""

        # Categories table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                keywords TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Documents table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT UNIQUE NOT NULL,
                file_name TEXT NOT NULL,
                file_type TEXT,
                file_size INTEGER,
                content TEXT,
                summary TEXT NOT NULL,
                category_id INTEGER,
                keywords TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)

        # Category keywords table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS category_keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                keyword TEXT NOT NULL,
                regex_pattern TEXT NOT NULL,
                priority INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)

        # Ingestion log table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS ingestion_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT NOT NULL,
                event_type TEXT NOT NULL,
                status TEXT NOT NULL,
                error_message TEXT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create indexes for better query performance
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_documents_category
            ON documents(category_id)
        """)

        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_keywords_category
            ON category_keywords(category_id)
        """)

    # Category operations
    async def create_category(
        self,
        name: str,
        description: str,
        keywords: List[str]
    ) -> int:
        """Create a new category"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO categories (name, description, keywords)
                VALUES (?, ?, ?)
                """,
                (name, description, json.dumps(keywords, ensure_ascii=False))
            )
            await db.commit()
            return cursor.lastrowid

    async def get_all_categories(self) -> List[Dict]:
        """Get all categories"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM categories ORDER BY name")
            rows = await cursor.fetchall()

            result = []
            for row in rows:
                result.append({
                    "id": row["id"],
                    "name": row["name"],
                    "description": row["description"],
                    "keywords": json.loads(row["keywords"]) if row["keywords"] else []
                })
            return result

    async def get_category_by_name(self, name: str) -> Optional[Dict]:
        """Get category by name"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM categories WHERE name = ?",
                (name,)
            )
            row = await cursor.fetchone()

            if row:
                return {
                    "id": row["id"],
                    "name": row["name"],
                    "description": row["description"],
                    "keywords": json.loads(row["keywords"]) if row["keywords"] else []
                }
            return None

    # Document operations
    async def create_document(
        self,
        file_path: str,
        file_name: str,
        file_type: str,
        file_size: int,
        summary: str,
        content: str = None,
        category_id: int = None,
        keywords: List[str] = None
    ) -> int:
        """Create a new document"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO documents (file_path, file_name, file_type, file_size,
                                       content, summary, category_id, keywords)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    file_path,
                    file_name,
                    file_type,
                    file_size,
                    content,
                    summary,
                    category_id,
                    json.dumps(keywords or [], ensure_ascii=False)
                )
            )
            await db.commit()
            return cursor.lastrowid

    async def get_document_by_id(self, doc_id: int) -> Optional[Dict]:
        """Get document by ID"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT d.*,
                       c.name as category_name
                FROM documents d
                LEFT JOIN categories c ON d.category_id = c.id
                WHERE d.id = ?
                """,
                (doc_id,)
            )
            row = await cursor.fetchone()

            if row:
                return {
                    "id": row["id"],
                    "file_name": row["file_name"],
                    "file_path": row["file_path"],
                    "file_type": row["file_type"],
                    "summary": row["summary"],
                    "category_id": row["category_id"],
                    "category_name": row["category_name"],
                    "keywords": json.loads(row["keywords"]) if row["keywords"] else [],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None

    async def get_document_by_path(self, file_path: str) -> Optional[Dict]:
        """Get document by file path"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT d.*,
                       c.name as category_name
                FROM documents d
                LEFT JOIN categories c ON d.category_id = c.id
                WHERE d.file_path = ?
                """,
                (file_path,)
            )
            row = await cursor.fetchone()

            if row:
                return {
                    "id": row["id"],
                    "file_name": row["file_name"],
                    "file_path": row["file_path"],
                    "file_type": row["file_type"],
                    "summary": row["summary"],
                    "category_id": row["category_id"],
                    "category_name": row["category_name"],
                    "keywords": json.loads(row["keywords"]) if row["keywords"] else [],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                }
            return None

    async def search_documents(
        self,
        category_id: int = None,
        keywords: List[str] = None,
        limit: int = 20
    ) -> List[Dict]:
        """Search documents by category and/or keywords"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            query = """
                SELECT d.*,
                       c.name as category_name
                FROM documents d
                LEFT JOIN categories c ON d.category_id = c.id
                WHERE 1=1
            """
            params = []

            if category_id:
                query += " AND d.category_id = ?"
                params.append(category_id)

            if keywords:
                keyword_conditions = []
                for keyword in keywords:
                    keyword_conditions.append("d.keywords LIKE ?")
                    params.append(f'%{keyword}%')
                if keyword_conditions:
                    query += " AND (" + " OR ".join(keyword_conditions) + ")"

            query += " ORDER BY d.created_at DESC LIMIT ?"
            params.append(limit)

            cursor = await db.execute(query, params)
            rows = await cursor.fetchall()

            result = []
            for row in rows:
                result.append({
                    "id": row["id"],
                    "file_name": row["file_name"],
                    "file_path": row["file_path"],
                    "file_type": row["file_type"],
                    "summary": row["summary"],
                    "category_id": row["category_id"],
                    "category_name": row["category_name"],
                    "keywords": json.loads(row["keywords"]) if row["keywords"] else [],
                    "created_at": row["created_at"],
                    "updated_at": row["updated_at"]
                })
            return result

    # Keyword operations
    async def add_category_keywords(
        self,
        category_id: int,
        keywords: List[str],
        priority: int = 0
    ):
        """Add keywords to a category"""
        async with aiosqlite.connect(self.db_path) as db:
            for keyword in keywords:
                # Create regex pattern (fuzzy match with optional characters)
                regex_pattern = keyword

                await db.execute(
                    """
                    INSERT INTO category_keywords (category_id, keyword, regex_pattern, priority)
                    VALUES (?, ?, ?, ?)
                    """,
                    (category_id, keyword, regex_pattern, priority)
                )
            await db.commit()

    async def get_keywords_by_category(self, category_id: int) -> List[Dict]:
        """Get all keywords for a category"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT * FROM category_keywords
                WHERE category_id = ?
                ORDER BY priority DESC, keyword
                """,
                (category_id,)
            )
            rows = await cursor.fetchall()

            return [
                {
                    "id": row["id"],
                    "category_id": row["category_id"],
                    "keyword": row["keyword"],
                    "regex_pattern": row["regex_pattern"],
                    "priority": row["priority"]
                }
                for row in rows
            ]


# Global storage manager instance
storage_manager = StorageManager()
