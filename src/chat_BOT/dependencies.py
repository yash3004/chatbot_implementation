from fastapi import Request, Depends
from .config import Config, load_config
from .services import EmbeddingService, VectorStore, LLMService, DocumentProcessor
from qdrant_client import QdrantClient

# Global instances
_config = None
_embedding_service = None
_vector_store = None
_llm_service = None
_document_processor = None

def get_config() -> Config:
    global _config
    if _config is None:
        _config = load_config()
    return _config

def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        config = get_config()
        _embedding_service = EmbeddingService(config.gemini.api_key, config.embedding.model)
    return _embedding_service

def get_vector_store() -> VectorStore:
    global _vector_store
    if _vector_store is None:
        config = get_config()
        client = QdrantClient(host=config.qdrant.host, port=config.qdrant.port)
        _vector_store = VectorStore(client, config.qdrant.collection_name, config.qdrant.vector_size)
    return _vector_store

def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        config = get_config()
        _llm_service = LLMService(config.gemini.api_key, config.gemini.model)
    return _llm_service

def get_document_processor() -> DocumentProcessor:
    global _document_processor
    if _document_processor is None:
        config = get_config()
        _document_processor = DocumentProcessor(config.embedding.chunk_size, config.embedding.chunk_overlap)
    return _document_processor
    

