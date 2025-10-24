"""Configuration management for the YouTube RAG Chatbot."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    model_config = {"env_file": ".env", "case_sensitive": False}
    
    # YouTube API
    youtube_api_key: str = ""
    
    # Gemini API
    gemini_api_key: str = ""
    
    # Local LLM (Ollama)
    use_local_llm: bool = False
    local_llm_model: str = "gemma3:4b"
    ollama_base_url: str = "http://localhost:11434"
    
    # Vector Database
    vector_db: str = "faiss"  # Options: faiss, chroma, pinecone
    
    # Pinecone (optional)
    pinecone_api_key: Optional[str] = None
    pinecone_environment: Optional[str] = None
    pinecone_index_name: str = "youtube-rag"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # RAG Configuration
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k_results: int = 5
    temperature: float = 0.3
    
    # Embedding Model
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"


# Global settings instance
settings = Settings()
