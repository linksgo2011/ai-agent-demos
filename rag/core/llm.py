
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain_openai import ChatOpenAI
from core.config import settings

def get_embeddings():
    if settings.EMBEDDING_PROVIDER == "openai":
        return OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            openai_api_key=settings.OPENAI_API_KEY
        )
    else:
        # Default to HuggingFace
        return HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)

def get_llm():
    return ChatOpenAI(
        model=settings.LLM_MODEL,
        openai_api_key=settings.OPENAI_API_KEY,
        base_url=settings.LLM_BASE_URL
    )
