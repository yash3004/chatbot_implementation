import os
import yaml
from dataclasses import dataclass
from typing import Optional

@dataclass
class GeminiConfig:
    api_key: str
    model: str = "gemini-1.5-flash"

@dataclass
class QdrantConfig:
    host: str = "localhost"
    port: int = 6333
    collection_name: str = "documents"
    vector_size: int = 768

@dataclass
class FastAPIConfig:
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 1
    title: str = "RAG Chatbot API"
    description: str = "Simple RAG-based chatbot"

@dataclass
class EmbeddingConfig:
    model: str = "all-MiniLM-L6-v2"
    chunk_size: int = 500
    chunk_overlap: int = 50

@dataclass
class Config:
    gemini: GeminiConfig
    qdrant: QdrantConfig
    fastapi: FastAPIConfig
    embedding: EmbeddingConfig

def load_config(config_path: str = "config.yaml") -> Config:
    with open(config_path, 'r') as f:
        data = yaml.safe_load(f)
    
    # Replace environment variables
    def replace_env_vars(obj):
        if isinstance(obj, dict):
            return {k: replace_env_vars(v) for k, v in obj.items()}
        elif isinstance(obj, str) and obj.startswith('${') and obj.endswith('}'):
            env_var = obj[2:-1]
            if ':' in env_var:
                var_name, default = env_var.split(':', 1)
                return os.getenv(var_name, default)
            return os.getenv(env_var)
        return obj
    
    data = replace_env_vars(data)
    
    return Config(
        gemini=GeminiConfig(**data['gemini']),
        qdrant=QdrantConfig(**data['qdrant']),
        fastapi=FastAPIConfig(**data['fastapi']),
        embedding=EmbeddingConfig(**data['embedding'])
    )