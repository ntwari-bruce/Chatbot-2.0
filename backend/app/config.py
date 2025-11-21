"""
Configuration settings for RAG data collection service.
"""
import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    # OpenAI Configuration
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    embed_model: str = Field("text-embedding-3-large", env="EMBED_MODEL")
    teacher_model: str = Field("gpt-4o-mini", env="TEACHER_MODEL")
    teacher_disabled: bool = Field(False, env="TEACHER_DISABLED")
    
    # File Paths
    index_path: str = Field("data/faiss_index.bin", env="INDEX_PATH")
    meta_path: str = Field("data/faiss_meta.jsonl", env="META_PATH")
    chunks_jsonl: str = Field("data/chunks/student_handbook.jsonl", env="CHUNKS_JSONL")
    sft_out: str = Field("data/training/sft.jsonl", env="SFT_OUT")
    
    # Retrieval Settings
    top_k: int = Field(6, env="TOP_K")
    
    # Server Settings
    port: int = Field(5000, env="PORT")
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

# Global settings instance
settings = Settings()