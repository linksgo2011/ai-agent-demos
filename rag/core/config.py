
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # App
    ENV: str = "development"
    PROJECT_NAME: str = "RAG Demo"
    
    # LLM & Embedding
    OPENAI_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.deepseek.com"
    LLM_MODEL: str = "deepseek-chat"
    EMBEDDING_PROVIDER: str = "huggingface" # openai or huggingface
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Database
    SQLITE_URL: str = "sqlite:///./metadata.db"
    MILVUS_URI: str = os.path.abspath("./milvus_demo.db")
    
    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
