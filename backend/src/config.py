"""Knowledge Base System Configuration"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_reload: bool = False

    # Database Configuration
    db_path: str = "./data/knowledge_base.db"

    # Vector Database Configuration
    chroma_persist_dir: str = "./data/chroma"
    chroma_collection_name: str = "knowledge_summaries"

    # Directory Configuration
    source_dir: str = "./data/docs"

    # LLM Configuration
    llm_api_key: str = ""
    llm_model: str = "gpt-4"
    llm_base_url: str = "https://api.openai.com/v1"

    # Embedding Configuration
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536

    # Agent Configuration
    default_top_k: int = 5
    similarity_threshold: float = 0.6

    # File Processing
    max_file_size_mb: int = 50
    supported_extensions: str = "pdf,md,txt,html,htm,docx"

    # Logging
    log_level: str = "INFO"
    log_path: str = "./logs"

    @property
    def supported_extensions_list(self) -> List[str]:
        """Return supported extensions as a list"""
        return [ext.strip() for ext in self.supported_extensions.split(",")]

    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
